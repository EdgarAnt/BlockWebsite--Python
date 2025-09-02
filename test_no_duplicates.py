#!/usr/bin/env python3
"""
Script para probar que no se crean duplicados en el JSON
cuando se bloquea el mismo sitio múltiples veces
"""

import os
import json
from website_blocker import SimpleWebsiteBlocker

def test_no_duplicates():
    """Prueba que no se crean duplicados al bloquear el mismo sitio"""
    print("=== Prueba de No Duplicados ===")
    
    # Limpiar archivo de estado previo
    state_file = "blocked_sites_state.json"
    if os.path.exists(state_file):
        os.remove(state_file)
        print("Archivo de estado anterior eliminado")
    
    blocker = SimpleWebsiteBlocker()
    
    # Establecer contraseña maestra
    blocker.set_master_password("test123")
    print("Contraseña maestra establecida")
    
    # Bloquear ejemplo.com por primera vez
    print("\n1. Bloqueando ejemplo.com por 60 segundos...")
    result1 = blocker.add_site("ejemplo.com", strict_mode=True, seconds=60, password="test123")
    print(f"Resultado: {result1}")
    
    # Mostrar estado del JSON
    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)
    print(f"Sitios en JSON: {list(state['sites'].keys())}")
    
    # Bloquear www.ejemplo.com (debería actualizar la entrada existente)
    print("\n2. Bloqueando www.ejemplo.com por 120 segundos...")
    result2 = blocker.add_site("www.ejemplo.com", strict_mode=True, seconds=120, password="test123")
    print(f"Resultado: {result2}")
    
    # Mostrar estado del JSON después
    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)
    print(f"Sitios en JSON después: {list(state['sites'].keys())}")
    print(f"Número total de entradas: {len(state['sites'])}")
    
    # Verificar que solo hay una entrada
    if len(state['sites']) == 1:
        print("✅ ÉXITO: Solo hay una entrada en el JSON (sin duplicados)")
        
        # Mostrar detalles de la entrada
        for domain, info in state['sites'].items():
            print(f"\nDominio: {domain}")
            print(f"Duración: {info['block_duration_seconds']} segundos")
            print(f"Modo: {info['mode']}")
    else:
        print(f"❌ ERROR: Se encontraron {len(state['sites'])} entradas (debería ser 1)")
        for domain in state['sites'].keys():
            print(f"  - {domain}")
    
    # Probar bloqueo de otro sitio diferente
    print("\n3. Bloqueando test.com por 30 segundos...")
    result3 = blocker.add_site("test.com", strict_mode=True, seconds=30, password="test123")
    print(f"Resultado: {result3}")
    
    # Mostrar estado final
    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)
    print(f"\nEstado final:")
    print(f"Número total de entradas: {len(state['sites'])}")
    for domain, info in state['sites'].items():
        print(f"  - {domain}: {info['block_duration_seconds']}s ({info['mode']})")
    
    # Verificar que ambos sitios están bloqueados correctamente
    print("\n4. Verificando bloqueos...")
    print(f"ejemplo.com bloqueado: {blocker.is_blocked('ejemplo.com')}")
    print(f"www.ejemplo.com bloqueado: {blocker.is_blocked('www.ejemplo.com')}")
    print(f"test.com bloqueado: {blocker.is_blocked('test.com')}")
    print(f"www.test.com bloqueado: {blocker.is_blocked('www.test.com')}")
    
    print("\n=== Prueba Completada ===")

if __name__ == "__main__":
    test_no_duplicates()