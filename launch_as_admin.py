#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Launcher que ejecuta la aplicación con permisos de administrador automáticamente
"""

import os
import sys
import ctypes
import subprocess
from pathlib import Path

def is_admin():
    """Verifica si el script se está ejecutando como administrador"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Relanza el script con permisos de administrador"""
    try:
        # Obtener la ruta del script principal
        script_dir = Path(__file__).parent
        main_script = script_dir / "main.py"
        
        if not main_script.exists():
            print(f"❌ No se encontró main.py en {script_dir}")
            return False
        
        print("🔐 Solicitando permisos de administrador...")
        
        # Ejecutar main.py como administrador
        result = ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",  # Ejecutar como administrador
            sys.executable,  # Python
            str(main_script),  # Script a ejecutar
            str(script_dir),  # Directorio de trabajo
            1  # Mostrar ventana
        )
        
        if result > 32:  # Éxito
            print("✅ Aplicación lanzada con permisos de administrador")
            return True
        else:
            print("❌ El usuario canceló la solicitud de permisos")
            return False
            
    except Exception as e:
        print(f"❌ Error lanzando como administrador: {e}")
        return False

def main():
    """Función principal del launcher"""
    print("🚀 LAUNCHER DEL BLOQUEADOR DE SITIOS WEB")
    print("="*50)
    
    # Verificar si ya somos administrador
    if is_admin():
        print("✅ Ya se está ejecutando como administrador")
        print("🔄 Ejecutando main.py directamente...")
        
        try:
            # Ejecutar main.py directamente
            script_dir = Path(__file__).parent
            main_script = script_dir / "main.py"
            
            if main_script.exists():
                os.chdir(script_dir)
                subprocess.run([sys.executable, str(main_script)], check=True)
            else:
                print(f"❌ No se encontró main.py en {script_dir}")
                
        except subprocess.CalledProcessError as e:
            print(f"❌ Error ejecutando main.py: {e}")
        except KeyboardInterrupt:
            print("\n⏹️ Aplicación interrumpida por el usuario")
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
    else:
        print("⚠️ Se requieren permisos de administrador para bloquear sitios")
        print("\n¿Deseas ejecutar la aplicación como administrador? (s/n): ", end="")
        
        try:
            response = input().lower().strip()
            
            if response in ['s', 'si', 'sí', 'y', 'yes']:
                success = run_as_admin()
                if success:
                    print("\n✅ Aplicación lanzada exitosamente")
                    print("💡 La ventana de la aplicación debería aparecer en unos segundos")
                else:
                    print("\n❌ No se pudo lanzar la aplicación como administrador")
                    print("\n🔧 Alternativas:")
                    print("   1. Ejecuta PowerShell como administrador")
                    print("   2. Navega a la carpeta del proyecto")
                    print("   3. Ejecuta: python main.py")
            else:
                print("\n⚠️ La aplicación se ejecutará sin permisos de administrador")
                print("   - Podrás ver la interfaz pero NO podrás bloquear sitios")
                print("   - Usa el botón 'Desbloqueo de Emergencia' si es necesario")
                
                # Ejecutar sin permisos
                try:
                    script_dir = Path(__file__).parent
                    main_script = script_dir / "main.py"
                    
                    if main_script.exists():
                        os.chdir(script_dir)
                        subprocess.run([sys.executable, str(main_script)])
                    else:
                        print(f"❌ No se encontró main.py en {script_dir}")
                        
                except KeyboardInterrupt:
                    print("\n⏹️ Aplicación interrumpida por el usuario")
                except Exception as e:
                    print(f"❌ Error ejecutando la aplicación: {e}")
                    
        except KeyboardInterrupt:
            print("\n\n⏹️ Operación cancelada por el usuario")
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
    
    print("\n🏁 Launcher finalizado")
    input("Presiona Enter para cerrar...")

if __name__ == "__main__":
    main()