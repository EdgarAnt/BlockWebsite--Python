#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from site_state_manager import SiteStateManager
from datetime import datetime
import json

def test_cleanup():
    print("=== Test de Limpieza de Sitios Expirados ===")
    
    # Crear instancia del state manager
    state_manager = SiteStateManager()
    
    print("\n1. Estado antes de la limpieza:")
    with open('blocked_sites_state.json', 'r', encoding='utf-8') as f:
        current_state = json.load(f)
    
    for domain, info in current_state['sites'].items():
        expires_at = datetime.fromisoformat(info['expires_at'])
        now = datetime.now()
        status = "EXPIRADO" if now >= expires_at else "ACTIVO"
        print(f"  - {domain}: {status} (expira: {expires_at.strftime('%H:%M:%S')})")
    
    print("\n2. Ejecutando limpieza...")
    expired_count = state_manager.clear_expired_sites()
    print(f"   Sitios eliminados: {expired_count}")
    
    print("\n3. Estado después de la limpieza:")
    active_sites = state_manager.get_active_sites()
    if active_sites:
        for site in active_sites:
            print(f"  - {site['domain']}: ACTIVO (modo: {site['mode']})")
    else:
        print("  No hay sitios activos")
    
    print("\n4. Verificando archivo JSON actualizado:")
    with open('blocked_sites_state.json', 'r', encoding='utf-8') as f:
        updated_state = json.load(f)
    
    if updated_state['sites']:
        for domain, info in updated_state['sites'].items():
            print(f"  - {domain}: {info['mode']} (activo: {info.get('active', True)})")
    else:
        print("  Archivo JSON limpio - no hay sitios")

if __name__ == "__main__":
    test_cleanup()