#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from site_state_manager import SiteStateManager
from datetime import datetime
import json

def debug_cleanup():
    print("=== Debug de Limpieza Detallado ===")
    
    # Crear instancia del state manager
    state_manager = SiteStateManager()
    
    print("\n1. Estado cargado en memoria:")
    print(f"   Sitios en memoria: {len(state_manager.state['sites'])}")
    
    for domain, info in state_manager.state['sites'].items():
        expires_at = datetime.fromisoformat(info['expires_at'])
        now = datetime.now()
        is_expired = now >= expires_at
        print(f"   - {domain}: expirado={is_expired}, expires_at={expires_at}, now={now}")
    
    print("\n2. Ejecutando _cleanup_expired_sites manualmente...")
    initial_count = len(state_manager.state["sites"])
    print(f"   Conteo inicial: {initial_count}")
    
    # Llamar directamente al método interno
    state_manager._cleanup_expired_sites()
    
    final_count = len(state_manager.state["sites"])
    print(f"   Conteo final: {final_count}")
    print(f"   Diferencia: {initial_count - final_count}")
    
    print("\n3. Estado en memoria después de cleanup:")
    for domain, info in state_manager.state['sites'].items():
        print(f"   - {domain}: {info}")
    
    print("\n4. Guardando estado manualmente...")
    state_manager._save_state()
    
    print("\n5. Verificando archivo guardado:")
    with open('blocked_sites_state.json', 'r', encoding='utf-8') as f:
        saved_state = json.load(f)
    
    print(f"   Sitios en archivo: {len(saved_state['sites'])}")
    for domain, info in saved_state['sites'].items():
        print(f"   - {domain}: {info['mode']} (activo: {info.get('active', True)})")

if __name__ == "__main__":
    debug_cleanup()