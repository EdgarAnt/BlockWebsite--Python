#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
from website_blocker import SimpleWebsiteBlocker
from friend_mode import FriendModeManager

def test_friend_mode():
    print("=== Prueba del Modo Amigo ===")
    
    # Inicializar componentes
    blocker = SimpleWebsiteBlocker()
    friend_manager = FriendModeManager()
    
    # Configurar email del amigo
    friend_manager.set_friend_email("test@example.com")
    print("✓ Email del amigo configurado")
    
    # Generar contraseña
    password = friend_manager.generate_password()
    print(f"✓ Contraseña generada: {password}")
    
    # Agregar sitio de prueba
    test_url = "www.example.com"
    print(f"\nAgregando sitio: {test_url}")
    
    result = blocker.add_site(test_url, friend_mode=True, minutes=60, password=password)
    print(f"✓ Resultado de add_site: {result}")
    
    # Verificar que se guardó
    friend_sites = blocker.get_friend_blocked_sites()
    print(f"\nSitios bloqueados en modo amigo: {friend_sites}")
    
    # Verificar archivo de estado
    try:
        import json
        with open('blocked_sites_state.json', 'r', encoding='utf-8') as f:
            state = json.load(f)
        print(f"\nContenido del archivo de estado:")
        print(json.dumps(state, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error leyendo archivo de estado: {e}")
    
    # Probar envío de contraseña
    print(f"\nProbando envío de contraseña...")
    success, message = friend_manager.send_password_to_friend(password, test_url, 60)
    print(f"✓ Resultado del envío: {success} - {message}")
    
    print("\n=== Fin de la prueba ===")

if __name__ == "__main__":
    test_friend_mode()