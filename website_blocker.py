import os
import platform
import subprocess
from strict_mode_enhanced import StrictModeManagerEnhanced
from site_state_manager import SiteStateManager

class SimpleWebsiteBlocker:
    def __init__(self):
        self.system = platform.system()
        if self.system == "Windows":
            self.hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        else:
            self.hosts_path = "/etc/hosts"
        
        self.marker_start = "# === SIMPLE BLOCKER START ==="
        self.marker_end = "# === SIMPLE BLOCKER END ==="
        self.blocked_sites = set()
        self.strict_mode = StrictModeManagerEnhanced()
        self.state_manager = SiteStateManager()
        self.load_blocked_sites()
        self._sync_with_state_manager()
        self._cleanup_expired_sites()
    
    def load_blocked_sites(self):
        """Carga los sitios bloqueados desde el archivo hosts"""
        try:
            with open(self.hosts_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Buscar sitios entre los marcadores
            start_idx = content.find(self.marker_start)
            end_idx = content.find(self.marker_end)
            
            if start_idx != -1 and end_idx != -1:
                blocked_section = content[start_idx:end_idx + len(self.marker_end)]
                lines = blocked_section.split('\n')
                
                for line in lines:
                    line = line.strip()
                    if line.startswith('127.0.0.1') and not line.startswith('#'):
                        parts = line.split()
                        if len(parts) >= 2:
                            site = parts[1]
                            self.blocked_sites.add(site)
        except Exception as e:
            print(f"Error cargando sitios bloqueados: {e}")
    
    def _sync_with_state_manager(self):
        """Sincroniza los sitios bloqueados con el state manager"""
        try:
            # Primero limpiar sitios expirados
            self.state_manager.clear_expired_sites()
            
            # Limpiar blocked_sites y reconstruir desde state manager
            self.blocked_sites.clear()
            
            # Obtener todos los sitios activos del state manager
            all_active_sites = self.state_manager.get_active_sites()
            
            # Agregar sitios del state manager que estén activos
            for site_info in all_active_sites:
                domain = site_info['domain']
                self.blocked_sites.add(domain)
                
                # También agregar versión www/no-www
                if not domain.startswith('www.'):
                    self.blocked_sites.add(f'www.{domain}')
                else:
                    self.blocked_sites.add(domain[4:])
            
            # Actualizar archivo hosts
            self.update_hosts_file()
        except Exception as e:
            print(f"Error sincronizando con state manager: {e}")
    
    def add_site(self, url, strict_mode=False, friend_mode=False, days=0, hours=0, minutes=0, seconds=0, password=None):
        """Agrega un sitio a la lista de bloqueados"""
        # Limpiar la URL
        site = self.clean_url(url)
        if site:
            self.blocked_sites.add(site)
            # También agregar versión con www si no la tiene
            if not site.startswith('www.'):
                self.blocked_sites.add(f'www.{site}')
            else:
                # Si tiene www, agregar versión sin www
                self.blocked_sites.add(site[4:])
            
            # Si es modo estricto o amigo, usar el nuevo sistema de persistencia
            if strict_mode or friend_mode:
                # Calcular duración total en segundos
                total_seconds = (days * 86400) + (hours * 3600) + (minutes * 60) + seconds
                
                # Para modo amigo sin duración especificada, usar duración muy larga (permanente)
                if friend_mode and total_seconds == 0:
                    total_seconds = 365 * 24 * 3600  # 1 año (prácticamente permanente)
                
                # Verificar contraseña solo para modo estricto
                if strict_mode:
                    if password is None and not self.strict_mode.has_master_password():
                        return False
                    if password is not None and not self.strict_mode.verify_password(password):
                        return False
                
                # Usar la versión sin www como clave principal para evitar duplicados
                primary_site = site[4:] if site.startswith('www.') else site
                
                # Verificar si ya existe una entrada para este sitio (www o no-www)
                existing_www = self.state_manager.get_site_info(f'www.{primary_site}')
                existing_no_www = self.state_manager.get_site_info(primary_site)
                
                # Si ya existe, actualizar la entrada existente
                if existing_www or existing_no_www:
                    # Usar la clave que ya existe
                    existing_key = f'www.{primary_site}' if existing_www else primary_site
                    mode_type = "friend" if friend_mode else "strict"
                    if not self.state_manager.add_blocked_site(existing_key, total_seconds, mode_type, password):
                        return False
                else:
                    # Crear nueva entrada usando la versión sin www como principal
                    mode_type = "friend" if friend_mode else "strict"
                    if not self.state_manager.add_blocked_site(primary_site, total_seconds, mode_type, password):
                        return False
            else:
                # Modo normal - usar versión sin www como principal
                primary_site = site[4:] if site.startswith('www.') else site
                existing_www = self.state_manager.get_site_info(f'www.{primary_site}')
                existing_no_www = self.state_manager.get_site_info(primary_site)
                
                if existing_www or existing_no_www:
                    existing_key = f'www.{primary_site}' if existing_www else primary_site
                    self.state_manager.add_blocked_site(existing_key, 365 * 24 * 3600, "normal")
                else:
                    self.state_manager.add_blocked_site(primary_site, 365 * 24 * 3600, "normal")
            
            self.update_hosts_file()
            self.flush_dns()
            return True
        return False
    
    def remove_site(self, url, password=None):
        """Remueve un sitio de la lista de bloqueados"""
        site = self.clean_url(url)
        if site:
            # Verificar si está en el state manager (modo estricto)
            site_info = self.state_manager.get_site_info(site)
            www_site = f'www.{site}' if not site.startswith('www.') else site[4:]
            www_site_info = self.state_manager.get_site_info(www_site)
            
            # Verificar permisos según el modo
            if site_info:
                mode = site_info.get('mode')
                remaining_time = self.state_manager.get_remaining_time(site)
                
                if remaining_time and remaining_time > 0:
                    if mode == 'strict':
                        if password is None or not self.strict_mode.verify_password(password):
                            remaining_formatted = self.state_manager.get_remaining_time_formatted(site)
                            return False, f"Sitio en modo estricto. Tiempo restante: {remaining_formatted}"
                    elif mode == 'friend':
                        # Para modo amigo, verificar contraseña específica del sitio
                        site_password = site_info.get('password')
                        if password is None or password != site_password:
                            return False, "Contraseña incorrecta. Solicita la contraseña a tu amigo."
            
            if www_site_info:
                mode = www_site_info.get('mode')
                remaining_time = self.state_manager.get_remaining_time(www_site)
                
                if remaining_time and remaining_time > 0:
                    if mode == 'strict':
                        if password is None or not self.strict_mode.verify_password(password):
                            remaining_formatted = self.state_manager.get_remaining_time_formatted(www_site)
                            return False, f"Sitio en modo estricto. Tiempo restante: {remaining_formatted}"
                    elif mode == 'friend':
                        # Para modo amigo, verificar contraseña específica del sitio
                        site_password = www_site_info.get('password')
                        if password is None or password != site_password:
                            return False, "Contraseña incorrecta. Solicita la contraseña a tu amigo."
            
            # Si llegamos aquí, podemos desbloquear
            # Remover del state manager
            self.state_manager.remove_blocked_site(site)
            self.state_manager.remove_blocked_site(www_site)
            
            # Remover de blocked_sites
            self.blocked_sites.discard(site)
            self.blocked_sites.discard(f'www.{site}')
            if site.startswith('www.'):
                self.blocked_sites.discard(site[4:])
            
            self.update_hosts_file()
            self.flush_dns()
            return True, "Sitio desbloqueado correctamente"
        return False, "URL inválida"
    
    def clean_url(self, url):
        """Limpia la URL para obtener solo el dominio"""
        if not url:
            return None
        
        # Remover protocolo
        url = url.replace('https://', '').replace('http://', '')
        # Remover path
        url = url.split('/')[0]
        # Remover puerto
        url = url.split(':')[0]
        
        return url.strip().lower()
    
    def update_hosts_file(self):
        """Actualiza el archivo hosts con los sitios bloqueados"""
        try:
            # Leer contenido actual
            with open(self.hosts_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Remover sección anterior si existe
            start_idx = content.find(self.marker_start)
            end_idx = content.find(self.marker_end)
            
            if start_idx != -1 and end_idx != -1:
                # Remover sección completa incluyendo el salto de línea
                before = content[:start_idx].rstrip()
                after = content[end_idx + len(self.marker_end):].lstrip('\n')
                content = before + ('\n' if before else '') + after
            
            # Agregar nueva sección si hay sitios bloqueados
            if self.blocked_sites:
                new_section = f"\n{self.marker_start}\n"
                for site in sorted(self.blocked_sites):
                    new_section += f"127.0.0.1 {site}\n"
                new_section += f"{self.marker_end}\n"
                content += new_section
            
            # Escribir archivo
            with open(self.hosts_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
        except PermissionError:
            print("Error: Se requieren permisos de administrador para modificar el archivo hosts")
            return False
        except Exception as e:
            print(f"Error actualizando archivo hosts: {e}")
            return False
    
    def flush_dns(self):
        """Limpia la caché DNS"""
        try:
            if self.system == "Windows":
                subprocess.run(["ipconfig", "/flushdns"], capture_output=True)
            elif self.system == "Darwin":  # macOS
                subprocess.run(["sudo", "dscacheutil", "-flushcache"], capture_output=True)
            elif self.system == "Linux":
                subprocess.run(["sudo", "systemctl", "restart", "systemd-resolved"], capture_output=True)
        except Exception as e:
            print(f"Error limpiando caché DNS: {e}")
    
    def get_blocked_sites(self, mode=None):
        """Retorna la lista de sitios bloqueados, opcionalmente filtrados por modo"""
        # Limpiar sitios expirados y sincronizar antes de devolver la lista
        self._sync_with_state_manager()
        
        if mode is None:
            # Devolver todos los sitios
            return sorted(list(self.blocked_sites))
        else:
            # Filtrar por modo específico
            filtered_sites = []
            active_sites = self.state_manager.get_active_sites(mode=mode)
            
            for site_info in active_sites:
                domain = site_info['domain']
                # Agregar tanto la versión original como www/no-www
                filtered_sites.append(domain)
                if not domain.startswith('www.'):
                    www_version = f'www.{domain}'
                    if www_version in self.blocked_sites:
                        filtered_sites.append(www_version)
                else:
                    no_www_version = domain[4:]
                    if no_www_version in self.blocked_sites:
                        filtered_sites.append(no_www_version)
            
            return sorted(list(set(filtered_sites)))
    
    def get_normal_blocked_sites(self):
        """Retorna solo los sitios bloqueados en modo normal"""
        return self.get_blocked_sites(mode="normal")
    
    def get_strict_blocked_sites(self):
        """Obtiene solo los sitios bloqueados en modo estricto"""
        return self.get_blocked_sites(mode="strict")
    
    def get_friend_blocked_sites(self):
        """Obtiene solo los sitios bloqueados en modo amigo"""
        return self.get_blocked_sites(mode="friend")
    
    def clear_all_blocks(self):
        """Desbloquea todos los sitios (solo modo normal)"""
        # Solo limpiar sitios en modo normal
        all_sites = self.state_manager.get_all_blocked_sites()
        sites_to_remove = []
        
        for domain, info in all_sites.items():
            if info.get('mode') != 'strict':
                sites_to_remove.append(domain)
        
        for site in sites_to_remove:
            self.state_manager.remove_blocked_site(site)
            self.blocked_sites.discard(site)
        
        self.update_hosts_file()
        self.flush_dns()
        return True
    
    def is_blocked(self, url):
        """Verifica si un sitio está bloqueado"""
        site = self.clean_url(url)
        return site in self.blocked_sites if site else False
    
    def is_in_strict_mode(self, url):
        """Verifica si un sitio está en modo estricto"""
        site = self.clean_url(url)
        if not site:
            return False
        
        site_info = self.state_manager.get_site_info(site)
        www_site = f'www.{site}' if not site.startswith('www.') else site[4:]
        www_site_info = self.state_manager.get_site_info(www_site)
        
        return ((site_info and site_info.get('mode') == 'strict') or 
                (www_site_info and www_site_info.get('mode') == 'strict'))
    
    def get_strict_sites_info(self):
        """Obtiene información de sitios en modo estricto"""
        strict_sites = []
        active_sites = self.state_manager.get_active_sites(mode="strict")
        
        for site_info in active_sites:
            domain = site_info.get('domain')
            remaining_time = self.state_manager.get_remaining_time(domain)
            if remaining_time and remaining_time > 0:
                strict_sites.append({
                    'domain': domain,
                    'remaining_time': remaining_time,
                    'remaining_formatted': self.state_manager.get_remaining_time_formatted(domain),
                    'expiration_time': site_info.get('expires_at')
                })
        
        return strict_sites
    
    def set_master_password(self, password):
        """Establece la contraseña maestra para modo estricto"""
        return self.strict_mode.set_master_password(password)
    
    def has_master_password(self):
        """Verifica si hay contraseña maestra configurada"""
        return self.strict_mode.has_master_password()
    
    def verify_master_password(self, password):
        """Verifica la contraseña maestra"""
        return self.strict_mode.verify_password(password)
    
    def clear_all_strict_blocks(self, password):
        """Limpia todos los bloqueos estrictos"""
        if not self.strict_mode.verify_password(password):
            return False, "Contraseña incorrecta"
        
        # Obtener todos los sitios en modo estricto
        all_sites = self.state_manager.get_all_blocked_sites()
        strict_sites = [domain for domain, info in all_sites.items() 
                      if info.get('mode') == 'strict']
        
        # Remover sitios estrictos
        for site in strict_sites:
            self.state_manager.remove_blocked_site(site)
            self.blocked_sites.discard(site)
        
        self.update_hosts_file()
        self.flush_dns()
        return True, f"Se desbloquearon {len(strict_sites)} sitios del modo estricto"
    
    def _cleanup_expired_sites(self):
        """Limpia automáticamente los sitios expirados"""
        expired_count = self.state_manager.clear_expired_sites()
        if expired_count > 0:
            # Sincronizar con blocked_sites después de limpiar
            self._sync_with_state_manager()
            self.update_hosts_file()
            self.flush_dns()
        return expired_count
    
    def get_cleanup_stats(self):
        """Obtiene estadísticas de limpieza y estado actual"""
        return self.state_manager.get_stats()