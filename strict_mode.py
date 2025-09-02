import json
import os
import hashlib
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple

class StrictModeManager:
    def __init__(self):
        self.config_file = "strict_config.json"
        self.password_hash = None
        self.blocked_sites_timers = {}  # {site: {"end_time": timestamp, "password_hash": hash}}
        self.load_config()
    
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
                'blocked_sites_timers': self.blocked_sites_timers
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
        """Verifica si la contraseña es correcta"""
        if not self.password_hash:
            return False
        return self.hash_password(password) == self.password_hash
    
    def has_master_password(self) -> bool:
        """Verifica si hay una contraseña maestra configurada"""
        return self.password_hash is not None
    
    def calculate_end_time(self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0) -> float:
        """Calcula el timestamp de finalización del bloqueo"""
        now = datetime.now()
        end_time = now + timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
        return end_time.timestamp()
    
    def add_strict_block(self, site: str, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0, password: str = None) -> bool:
        """Agrega un sitio al bloqueo estricto con temporizador"""
        try:
            # Si no hay contraseña específica, usar la maestra
            if password is None:
                if not self.password_hash:
                    return False
                password_hash = self.password_hash
            else:
                password_hash = self.hash_password(password)
            
            end_time = self.calculate_end_time(days, hours, minutes, seconds)
            
            self.blocked_sites_timers[site] = {
                'end_time': end_time,
                'password_hash': password_hash,
                'start_time': time.time(),
                'duration': {
                    'days': days,
                    'hours': hours,
                    'minutes': minutes,
                    'seconds': seconds
                }
            }
            
            self.save_config()
            return True
        except Exception as e:
            print(f"Error agregando bloqueo estricto: {e}")
            return False
    
    def is_site_in_strict_mode(self, site: str) -> bool:
        """Verifica si un sitio está en modo estricto"""
        return site in self.blocked_sites_timers
    
    def can_unblock_site(self, site: str, password: str = None) -> Tuple[bool, str]:
        """Verifica si un sitio puede ser desbloqueado"""
        if site not in self.blocked_sites_timers:
            return True, "El sitio no está en modo estricto"
        
        site_config = self.blocked_sites_timers[site]
        current_time = time.time()
        
        # Verificar si el tiempo ha expirado
        if current_time >= site_config['end_time']:
            # Tiempo expirado, remover del modo estricto
            del self.blocked_sites_timers[site]
            self.save_config()
            return True, "El tiempo de bloqueo ha expirado"
        
        # Si se proporciona contraseña, verificarla
        if password is not None:
            if self.hash_password(password) == site_config['password_hash']:
                # Contraseña correcta, remover del modo estricto
                del self.blocked_sites_timers[site]
                self.save_config()
                return True, "Contraseña correcta"
            else:
                return False, "Contraseña incorrecta"
        
        # Calcular tiempo restante
        remaining_time = site_config['end_time'] - current_time
        remaining_hours = int(remaining_time // 3600)
        remaining_minutes = int((remaining_time % 3600) // 60)
        remaining_seconds = int(remaining_time % 60)
        
        if remaining_hours > 0:
            time_str = f"{remaining_hours}h {remaining_minutes}m {remaining_seconds}s"
        elif remaining_minutes > 0:
            time_str = f"{remaining_minutes}m {remaining_seconds}s"
        else:
            time_str = f"{remaining_seconds}s"
        
        return False, f"Sitio bloqueado por {time_str} más. Ingresa la contraseña para desbloquearlo."
    
    def get_strict_sites_info(self) -> Dict[str, Dict]:
        """Obtiene información de todos los sitios en modo estricto"""
        current_time = time.time()
        active_sites = {}
        expired_sites = []
        
        for site, config in self.blocked_sites_timers.items():
            if current_time >= config['end_time']:
                expired_sites.append(site)
            else:
                remaining_time = config['end_time'] - current_time
                remaining_hours = int(remaining_time // 3600)
                remaining_minutes = int((remaining_time % 3600) // 60)
                remaining_seconds = int(remaining_time % 60)
                
                active_sites[site] = {
                    'remaining_time': remaining_time,
                    'remaining_hours': remaining_hours,
                    'remaining_minutes': remaining_minutes,
                    'remaining_seconds': remaining_seconds,
                    'start_time': config['start_time'],
                    'end_time': config['end_time'],
                    'duration': config['duration']
                }
        
        # Limpiar sitios expirados
        for site in expired_sites:
            del self.blocked_sites_timers[site]
        
        if expired_sites:
            self.save_config()
        
        return active_sites
    
    def clear_all_strict_blocks(self, password: str) -> bool:
        """Limpia todos los bloqueos estrictos con contraseña"""
        if not self.verify_password(password):
            return False
        
        self.blocked_sites_timers.clear()
        self.save_config()
        return True
    
    def extend_block_time(self, site: str, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0) -> bool:
        """Extiende el tiempo de bloqueo de un sitio"""
        if site not in self.blocked_sites_timers:
            return False
        
        try:
            additional_time = timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds).total_seconds()
            self.blocked_sites_timers[site]['end_time'] += additional_time
            self.save_config()
            return True
        except Exception as e:
            print(f"Error extendiendo tiempo de bloqueo: {e}")
            return False