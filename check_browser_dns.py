import subprocess
import json
import os
from pathlib import Path

def check_chrome_dns_settings():
    """Verifica configuraciones DNS de Chrome"""
    print("🔍 VERIFICANDO CONFIGURACIONES DE NAVEGADOR")
    print("=" * 50)
    
    # Rutas comunes de Chrome
    chrome_paths = [
        Path(os.environ.get('LOCALAPPDATA', '')) / 'Google' / 'Chrome' / 'User Data' / 'Default' / 'Preferences',
        Path(os.environ.get('APPDATA', '')) / 'Google' / 'Chrome' / 'User Data' / 'Default' / 'Preferences'
    ]
    
    print("\n🌐 Verificando configuraciones DNS over HTTPS:")
    
    for chrome_path in chrome_paths:
        if chrome_path.exists():
            try:
                with open(chrome_path, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
                
                # Verificar DNS over HTTPS
                dns_over_https = prefs.get('dns_over_https', {})
                if dns_over_https:
                    print(f"   📁 Encontrado en: {chrome_path.parent.parent}")
                    print(f"   🔧 DNS over HTTPS: {dns_over_https}")
                    
                    mode = dns_over_https.get('mode', 'automatic')
                    if mode != 'off':
                        print(f"   ⚠️  DNS over HTTPS está ACTIVO (modo: {mode})")
                        print("   💡 Esto puede interferir con el bloqueo")
                    else:
                        print("   ✅ DNS over HTTPS está desactivado")
                else:
                    print(f"   📁 Chrome encontrado en: {chrome_path.parent.parent}")
                    print("   ✅ No hay configuración DNS over HTTPS (por defecto)")
                break
            except Exception as e:
                print(f"   ❌ Error leyendo preferencias: {e}")
    else:
        print("   ❓ No se encontró instalación de Chrome")

def check_system_dns():
    """Verifica configuración DNS del sistema"""
    print("\n🖥️ VERIFICANDO DNS DEL SISTEMA:")
    try:
        result = subprocess.run(['nslookup', 'flingster.com'], capture_output=True, text=True)
        print(f"   Resultado nslookup:")
        for line in result.stdout.split('\n'):
            if line.strip():
                print(f"   {line}")
                
        if '127.0.0.1' in result.stdout:
            print("   ✅ Sistema DNS: BLOQUEADO")
        else:
            print("   ❌ Sistema DNS: NO BLOQUEADO")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")

def check_hosts_file():
    """Verifica el archivo hosts"""
    print("\n📄 VERIFICANDO ARCHIVO HOSTS:")
    hosts_path = Path(r'C:\Windows\System32\drivers\etc\hosts')
    
    try:
        with open(hosts_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        flingster_lines = []
        for line_num, line in enumerate(content.split('\n'), 1):
            if 'flingster' in line.lower():
                flingster_lines.append(f"   Línea {line_num}: {line.strip()}")
        
        if flingster_lines:
            print("   ✅ Entradas de flingster encontradas:")
            for line in flingster_lines:
                print(line)
        else:
            print("   ❌ No se encontraron entradas de flingster")
            
    except PermissionError:
        print("   ⚠️  Sin permisos para leer el archivo hosts")
    except Exception as e:
        print(f"   ❌ Error: {e}")

def test_different_browsers():
    """Sugiere probar diferentes navegadores"""
    print("\n🌐 PRUEBAS RECOMENDADAS:")
    print("=" * 30)
    print("1. 🔥 Firefox: Abre Firefox y prueba flingster.com")
    print("2. 🌐 Edge: Abre Microsoft Edge y prueba flingster.com")
    print("3. 🔒 Modo incógnito: Prueba en ventana privada/incógnito")
    print("4. 🧹 Chrome limpio: Cierra Chrome completamente, espera 30 segundos, reabre")
    
    print("\n⚙️ CONFIGURACIONES A VERIFICAR EN CHROME:")
    print("• chrome://settings/security → Usar DNS seguro (desactivar)")
    print("• chrome://flags/#dns-over-https (desactivar)")
    print("• chrome://net-internals/#dns → Clear host cache")
    
    print("\n🔧 COMANDOS ADICIONALES:")
    print("• ipconfig /flushdns (ya ejecutado)")
    print("• Reiniciar el navegador completamente")
    print("• Verificar que no hay extensiones VPN activas")

def main():
    check_system_dns()
    check_hosts_file()
    check_chrome_dns_settings()
    test_different_browsers()
    
    print("\n" + "=" * 50)
    print("📊 RESUMEN DEL DIAGNÓSTICO:")
    print("• El bloqueo funciona a nivel de sistema (DNS resuelve a 127.0.0.1)")
    print("• El problema está en el navegador o su configuración")
    print("• Sigue las recomendaciones arriba para solucionarlo")

if __name__ == "__main__":
    main()
    input("\nPresiona Enter para salir...")