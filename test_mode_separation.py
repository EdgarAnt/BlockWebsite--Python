#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from website_blocker import SimpleWebsiteBlocker
import json

def test_mode_separation():
    print("=== Test de Separación por Modo ===")
    
    # Crear instancia del blocker
    blocker = SimpleWebsiteBlocker()
    
    print("\n1. Estado actual del JSON:")
    with open('blocked_sites_state.json', 'r', encoding='utf-8') as f:
        current_state = json.load(f)
    
    for domain, info in current_state['sites'].items():
        print(f"  - {domain}: modo {info['mode']}")
    
    print("\n2. Sitios obtenidos por get_blocked_sites() (todos):")
    all_sites = blocker.get_blocked_sites()
    for site in all_sites:
        print(f"  - {site}")
    
    print("\n3. Sitios obtenidos por get_normal_blocked_sites():")
    normal_sites = blocker.get_normal_blocked_sites()
    for site in normal_sites:
        print(f"  - {site}")
    
    print("\n4. Sitios obtenidos por get_strict_blocked_sites():")
    strict_sites = blocker.get_strict_blocked_sites()
    for site in strict_sites:
        print(f"  - {site}")
    
    print("\n5. Información de sitios estrictos:")
    strict_info = blocker.get_strict_sites_info()
    for site_info in strict_info:
        print(f"  - {site_info['domain']}: {site_info['remaining_formatted']}")
    
    print("\n6. Verificación de separación:")
    print(f"  - Total de sitios: {len(all_sites)}")
    print(f"  - Sitios normales: {len(normal_sites)}")
    print(f"  - Sitios estrictos: {len(strict_sites)}")
    print(f"  - Suma normal + estricto: {len(normal_sites) + len(strict_sites)}")
    
    # Verificar que no hay solapamiento
    overlap = set(normal_sites) & set(strict_sites)
    if overlap:
        print(f"  ❌ ERROR: Sitios que aparecen en ambos modos: {overlap}")
    else:
        print(f"  ✅ Correcto: No hay solapamiento entre modos")
    
    # Verificar que la suma coincide
    if len(normal_sites) + len(strict_sites) == len(all_sites):
        print(f"  ✅ Correcto: La suma de sitios por modo coincide con el total")
    else:
        print(f"  ❌ ERROR: La suma no coincide con el total")

if __name__ == "__main__":
    test_mode_separation()