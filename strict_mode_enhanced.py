import json
import os
import hashlib
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from site_state_manager import SiteStateManager

class StrictModeManagerEnhanced:
    """Versión mejorada del StrictModeManager con persistencia JSON"""
    
    def __init__(self):
        self.config_file = "strict_config.json"
        self.password_hash = None
        self.blocked_sites_timers = {}  # Mantener compatibilidad
        self.state_manager = SiteStateManager("blocked_sites_state.json")
        self.load_config()
        self._migrate_old_data()
    
    def _migrate_old_data(self):
        """Migra datos del formato antiguo al nuevo sistema JSON"""
        if self.blocked_sites_timers:
            print("Migrando datos del formato antiguo...")
            current_time = time.time()
            
            for site, config in self.blocked_sites_timers.items():
                # Solo migrar sitios que aún están activos
                if current_time < config['end_time']:
                    remaining_seconds = int(config['end_time'] - current_time)
                    self.state_manager.add_blocked_site(
                        domain=site,
                        duration_seconds=remaining_seconds,
                        mode="strict"
                    )
            
            # Limpiar datos antiguos después de la migración
            self.blocked_sites_timers.clear()
            self.save_config()
            print("Migración completada.")
    
    def load_config(self):
        """Carga la configuración del modo estricto desde archivo"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.password_hash = config.get('password_hash')
                    self.blocked_sites_timers = config.get('blocked_sites_timers', {})
        except Exception as e:
            print(f"Error cargando configuración: {e}")
            self.blocked_sites_timers = {}
    
    def save_config(self):
        """Guarda la configuración del modo estricto"""
        try:
            config = {
                'password_hash': self.password_hash,
                'blocked_sites_timers': self.blocked_sites_timers  # Mantener por compatibilidad
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")
    
    def hash_password(self, password: str) -> str:
        """Genera hash de la contraseña"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def set_master_password(self, password: str) -> bool:
        """Establece la contraseña maestra para el modo estricto"""
        try:
            self.password_hash = self.hash_password(password)
            self.save_config()
            return True
        except Exception as e:
            print(f"Error estableciendo contraseña: {e}")
            return False
    
    def verify_password(self, password: str) -> bool:
        """Verifica la contraseña maestra"""
        if not self.password_hash:
            return False
        return self.hash_password(password) == self.password_hash
    
    def has_master_password(self) -> bool:
        """Verifica si hay una contraseña maestra establecida"""
        return self.password_hash is not None
    
    def calculate_end_time(self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0) -> float:
        """Calcula el tiempo de finalización del bloqueo"""
        duration = timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
        return time.time() + duration.total_seconds()
    
    def add_strict_block(self, site: str, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0, password: str = None) -> bool:
        """Agrega un sitio al bloqueo estricto con temporizador"""
        try:
            # Verificar contraseña si es necesario
            if password is None:
                if not self.password_hash:
                    return False
            else:
                if not self.verify_password(password):
                    return False
            
            # Calcular duración total en segundos
            total_seconds = (days * 86400) + (hours * 3600) + (minutes * 60) + seconds
            
            # Usar el nuevo sistema de persistencia
            success = self.state_manager.add_blocked_site(
                domain=site,
                duration_seconds=total_seconds,
                mode="strict"
            )
            
            return success
        except Exception as e:
            print(f"Error agregando bloqueo estricto: {e}")
            return False
    
    def is_site_in_strict_mode(self, site: str) -> bool:
        """Verifica si un sitio está en modo estricto"""
        return self.state_manager.is_site_blocked(site)
    
    def can_unblock_site(self, site: str, password: str = None) -> Tuple[bool, str]:
        """Verifica si un sitio puede ser desbloqueado"""
        site_info = self.state_manager.get_site_info(site)
        
        if not site_info:
            return True, "El sitio no está en modo estricto"
        
        # Verificar si el tiempo ha expirado
        remaining_time = self.state_manager.get_remaining_time(site)
        if remaining_time is None or remaining_time <= 0:
            # Tiempo expirado, remover del modo estricto
            self.state_manager.remove_blocked_site(site)
            return True, "El tiempo de bloqueo ha expirado"
        
        # Si se proporciona contraseña, verificarla
        if password is not None:
            if self.verify_password(password):
                # Contraseña correcta, permitir desbloqueo
                self.state_manager.remove_blocked_site(site)
                return True, "Sitio desbloqueado con contraseña maestra"
            else:
                return False, "Contraseña incorrecta"
        
        # Sin contraseña y tiempo no expirado
        remaining_formatted = self.state_manager.get_remaining_time_formatted(site)
        return False, f"Sitio bloqueado por {remaining_formatted} más"
    
    def get_strict_sites_info(self) -> Dict[str, Dict]:
        """Obtiene información de todos los sitios en modo estricto"""
        strict_sites = self.state_manager.get_sites_by_mode("strict")
        result = {}
        
        for site_info in strict_sites:
            domain = site_info['domain']
            remaining_seconds = self.state_manager.get_remaining_time(domain)
            
            if remaining_seconds and remaining_seconds > 0:
                remaining_hours = int(remaining_seconds // 3600)
                remaining_minutes = int((remaining_seconds % 3600) // 60)
                remaining_secs = int(remaining_seconds % 60)
                
                # Convertir timestamps ISO a formato timestamp para compatibilidad
                try:
                    start_time = datetime.fromisoformat(site_info['blocked_at']).timestamp()
                    end_time = datetime.fromisoformat(site_info['expires_at']).timestamp()
                except:
                    start_time = time.time()
                    end_time = start_time + remaining_seconds
                
                result[domain] = {
                    'remaining_time': remaining_seconds,
                    'remaining_hours': remaining_hours,
                    'remaining_minutes': remaining_minutes,
                    'remaining_seconds': remaining_secs,
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': {
                        'days': site_info['block_duration_seconds'] // 86400,
                        'hours': (site_info['block_duration_seconds'] % 86400) // 3600,
                        'minutes': (site_info['block_duration_seconds'] % 3600) // 60,
                        'seconds': site_info['block_duration_seconds'] % 60
                    }
                }
        
        return result
    
    def clear_all_strict_blocks(self, password: str) -> bool:
        """Limpia todos los bloqueos estrictos con contraseña"""
        if not self.verify_password(password):
            return False
        
        # Obtener todos los sitios en modo estricto y removerlos
        strict_sites = self.state_manager.get_sites_by_mode("strict")
        for site_info in strict_sites:
            self.state_manager.remove_blocked_site(site_info['domain'])
        
        return True
    
    def extend_block_time(self, site: str, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0) -> bool:
        """Extiende el tiempo de bloqueo de un sitio"""
        if not self.state_manager.is_site_blocked(site):
            return False
        
        try:
            additional_seconds = (days * 86400) + (hours * 3600) + (minutes * 60) + seconds
            return self.state_manager.extend_block_time(site, additional_seconds)
        except Exception as e:
            print(f"Error extendiendo tiempo de bloqueo: {e}")
            return False
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del modo estricto"""
        return self.state_manager.get_stats()
    
    def cleanup_expired_sites(self) -> int:
        """Limpia sitios expirados y retorna cuántos se eliminaron"""
        return self.state_manager.clear_expired_sites()

# Alias para mantener compatibilidad
StrictModeManager = StrictModeManagerEnhanced