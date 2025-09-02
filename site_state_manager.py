import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

class SiteStateManager:
    """Maneja la persistencia del estado de sitios bloqueados"""
    
    def __init__(self, state_file: str = "blocked_sites_state.json"):
        self.state_file = state_file
        self.state = self._load_state()
    
    def _load_state(self) -> Dict:
        """Carga el estado desde el archivo JSON"""
        if not os.path.exists(self.state_file):
            return {
                "version": "1.0",
                "sites": {},
                "last_updated": datetime.now().isoformat()
            }
        
        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
            
            # Limpiar sitios expirados al cargar
            self._cleanup_expired_sites(state)
            return state
        except (json.JSONDecodeError, FileNotFoundError) as e:
            print(f"Error cargando estado: {e}")
            return {
                "version": "1.0",
                "sites": {},
                "last_updated": datetime.now().isoformat()
            }
    
    def _save_state(self):
        """Guarda el estado actual al archivo JSON"""
        self.state["last_updated"] = datetime.now().isoformat()
        try:
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(self.state, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando estado: {e}")
    
    def _cleanup_expired_sites(self, state: Dict = None):
        """Elimina sitios expirados del estado"""
        if state is None:
            state = self.state
        
        now = datetime.now()
        expired_sites = []
        
        for domain, site_info in state["sites"].items():
            try:
                expires_at = datetime.fromisoformat(site_info["expires_at"])
                if now >= expires_at:
                    expired_sites.append(domain)
                    site_info["active"] = False
            except (ValueError, KeyError):
                # Si hay error en el formato de fecha, marcar como expirado
                expired_sites.append(domain)
        
        # Remover sitios expirados
        for domain in expired_sites:
            del state["sites"][domain]
    
    def add_blocked_site(self, domain: str, duration_seconds: int, mode: str = "strict", password: str = None) -> bool:
        """Agrega un sitio bloqueado al estado"""
        try:
            now = datetime.now()
            expires_at = now + timedelta(seconds=duration_seconds)
            
            site_data = {
                "domain": domain,
                "blocked_at": now.isoformat(),
                "block_duration_seconds": duration_seconds,
                "mode": mode,
                "expires_at": expires_at.isoformat(),
                "active": True
            }
            
            # Agregar contraseña si se proporciona (para modo amigo)
            if password is not None:
                site_data["password"] = password
            
            self.state["sites"][domain] = site_data
            
            self._save_state()
            return True
        except Exception as e:
            print(f"Error agregando sitio {domain}: {e}")
            return False
    
    def remove_blocked_site(self, domain: str) -> bool:
        """Remueve un sitio del estado de bloqueados"""
        try:
            if domain in self.state["sites"]:
                del self.state["sites"][domain]
                self._save_state()
                return True
            return False
        except Exception as e:
            print(f"Error removiendo sitio {domain}: {e}")
            return False
    
    def get_active_sites(self, mode: Optional[str] = None) -> List[Dict]:
        """Obtiene sitios activos, opcionalmente filtrados por modo"""
        self._cleanup_expired_sites()
        active_sites = []
        
        for domain, site_info in self.state["sites"].items():
            if site_info.get("active", True):
                if mode is None or site_info.get("mode") == mode:
                    active_sites.append(site_info.copy())
        
        return active_sites
    
    def get_site_info(self, domain: str) -> Optional[Dict]:
        """Obtiene información de un sitio específico"""
        self._cleanup_expired_sites()
        return self.state["sites"].get(domain)
    
    def get_remaining_time(self, domain: str) -> Optional[int]:
        """Obtiene el tiempo restante en segundos para un sitio"""
        site_info = self.get_site_info(domain)
        if not site_info:
            return None
        
        try:
            expires_at = datetime.fromisoformat(site_info["expires_at"])
            now = datetime.now()
            
            if now >= expires_at:
                return 0
            
            remaining = expires_at - now
            return int(remaining.total_seconds())
        except (ValueError, KeyError):
            return None
    
    def get_remaining_time_formatted(self, domain: str) -> str:
        """Obtiene el tiempo restante formateado como string"""
        remaining_seconds = self.get_remaining_time(domain)
        if remaining_seconds is None:
            return "Desconocido"
        
        if remaining_seconds <= 0:
            return "Expirado"
        
        # Convertir segundos a formato legible
        days = remaining_seconds // 86400
        hours = (remaining_seconds % 86400) // 3600
        minutes = (remaining_seconds % 3600) // 60
        seconds = remaining_seconds % 60
        
        parts = []
        if days > 0:
            parts.append(f"{days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        if seconds > 0 and not parts:  # Solo mostrar segundos si no hay unidades mayores
            parts.append(f"{seconds}s")
        
        return " ".join(parts) if parts else "0s"
    
    def is_site_blocked(self, domain: str) -> bool:
        """Verifica si un sitio está actualmente bloqueado"""
        site_info = self.get_site_info(domain)
        return site_info is not None and site_info.get("active", False)
    
    def get_sites_by_mode(self, mode: str) -> List[Dict]:
        """Obtiene todos los sitios de un modo específico"""
        return self.get_active_sites(mode=mode)
    
    def extend_block_time(self, domain: str, additional_seconds: int) -> bool:
        """Extiende el tiempo de bloqueo de un sitio"""
        try:
            if domain not in self.state["sites"]:
                return False
            
            site_info = self.state["sites"][domain]
            current_expires = datetime.fromisoformat(site_info["expires_at"])
            new_expires = current_expires + timedelta(seconds=additional_seconds)
            
            site_info["expires_at"] = new_expires.isoformat()
            site_info["block_duration_seconds"] += additional_seconds
            
            self._save_state()
            return True
        except Exception as e:
            print(f"Error extendiendo tiempo para {domain}: {e}")
            return False
    
    def get_all_domains(self) -> List[str]:
        """Obtiene lista de todos los dominios en el estado"""
        self._cleanup_expired_sites()
        return list(self.state["sites"].keys())
    
    def clear_expired_sites(self) -> int:
        """Limpia sitios expirados y retorna cuántos se eliminaron"""
        initial_count = len(self.state["sites"])
        self._cleanup_expired_sites()
        final_count = len(self.state["sites"])
        
        if initial_count != final_count:
            self._save_state()
        
        return initial_count - final_count
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del estado actual"""
        self._cleanup_expired_sites()
        
        total_sites = len(self.state["sites"])
        strict_sites = len([s for s in self.state["sites"].values() if s.get("mode") == "strict"])
        normal_sites = len([s for s in self.state["sites"].values() if s.get("mode") == "normal"])
        
        return {
            "total_sites": total_sites,
            "strict_mode_sites": strict_sites,
            "normal_mode_sites": normal_sites,
            "last_updated": self.state.get("last_updated", "Desconocido")
        }