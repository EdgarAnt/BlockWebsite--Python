#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para ejecutar el bloqueador de sitios web con permisos de administrador
"""

import sys
import os
import ctypes
import subprocess

def is_admin():
    """Verifica si el script se está ejecutando con permisos de administrador"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Ejecuta el script con permisos de administrador"""
    if is_admin():
        # Ya somos administrador, ejecutar la aplicación principal
        print("Ejecutando con permisos de administrador...")
        try:
            # Cambiar al directorio del script
            script_dir = os.path.dirname(os.path.abspath(__file__))
            os.chdir(script_dir)
            
            # Ejecutar la aplicación principal
            subprocess.run([sys.executable, "main_mode_selector.py"], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error al ejecutar la aplicación: {e}")
            input("Presiona Enter para continuar...")
        except Exception as e:
            print(f"Error inesperado: {e}")
            input("Presiona Enter para continuar...")
    else:
        # Solicitar permisos de administrador
        print("Solicitando permisos de administrador...")
        try:
            # Re-ejecutar este script con permisos de administrador
            ctypes.windll.shell32.ShellExecuteW(
                None, 
                "runas", 
                sys.executable, 
                f'"{__file__}"', 
                None, 
                1
            )
        except Exception as e:
            print(f"Error al solicitar permisos de administrador: {e}")
            input("Presiona Enter para continuar...")

if __name__ == "__main__":
    print("=" * 50)
    print("    BLOQUEADOR DE SITIOS WEB")
    print("    Ejecutando con permisos de administrador")
    print("=" * 50)
    print()
    
    run_as_admin()