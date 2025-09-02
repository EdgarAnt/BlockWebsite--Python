import subprocess
import sys
import os
from website_blocker import SimpleWebsiteBlocker

def test_dns_resolution(site):
    """Prueba la resolución DNS de un sitio"""
    print(f"\n🔍 Probando resolución DNS para {site}...")
    
    try:
        # Usar nslookup para probar resolución
        result = subprocess.run(
            ['nslookup', site], 
            capture_output=True, 
            text=True, 
            timeout=10
        )
        
        print(f"Código de salida: {result.returncode}")
        print(f"Salida completa:")
        print(result.stdout)
        
        if result.stderr:
            print(f"Errores:")
            print(result.stderr)
        
        # Analizar la salida
        output_lower = result.stdout.lower()
        if '127.0.0.1' in output_lower:
            print(f"✅ {site} está siendo bloqueado (resuelve a 127.0.0.1)")
            return True
        elif 'no se puede encontrar' in output_lower or 'can\'t find' in output_lower:
            print(f"⚠️ {site} no se puede resolver (posiblemente bloqueado)")
            return True
        else:
            print(f"❌ {site} NO está bloqueado (resuelve a IP real)")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"⏱️ Timeout al resolver {site} (posiblemente bloqueado)")
        return True
    except Exception as e:
        print(f"❌ Error al probar {site}: {e}")
        return False

def check_hosts_file():
    """Verifica el contenido del archivo hosts"""
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    
    print(f"\n📄 Verificando archivo hosts: {hosts_path}")
    
    try:
        with open(hosts_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        blocker_lines = []
        
        for i, line in enumerate(lines, 1):
            if 'youtube.com' in line.lower():
                blocker_lines.append(f"Línea {i}: {line.strip()}")
        
        if blocker_lines:
            print(f"✅ Encontradas {len(blocker_lines)} líneas con youtube.com:")
            for line in blocker_lines:
                print(f"   {line}")
        else:
            print("❌ No se encontraron líneas con youtube.com en el archivo hosts")
        
        return blocker_lines
        
    except PermissionError:
        print("❌ Sin permisos para leer el archivo hosts")
        return []
    except Exception as e:
        print(f"❌ Error leyendo archivo hosts: {e}")
        return []

def flush_dns():
    """Limpia la caché DNS"""
    print("\n🔄 Limpiando caché DNS...")
    try:
        result = subprocess.run(
            ['ipconfig', '/flushdns'], 
            capture_output=True, 
            text=True
        )
        print(f"Código de salida: {result.returncode}")
        print(f"Salida: {result.stdout}")
        if result.stderr:
            print(f"Errores: {result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error limpiando DNS: {e}")
        return False

def test_blocker_functionality():
    """Prueba la funcionalidad del bloqueador"""
    print("\n🧪 PROBANDO FUNCIONALIDAD DEL BLOQUEADOR")
    print("=" * 50)
    
    blocker = SimpleWebsiteBlocker()
    
    # Verificar sitios bloqueados
    blocked_sites = blocker.get_blocked_sites()
    print(f"Sitios actualmente bloqueados: {blocked_sites}")
    
    # Verificar si YouTube está en la lista
    youtube_blocked = any('youtube.com' in site for site in blocked_sites)
    print(f"YouTube en lista de bloqueados: {youtube_blocked}")
    
    return blocked_sites

def main():
    print("🧪 PRUEBA ESPECÍFICA DE BLOQUEO DE YOUTUBE")
    print("=" * 60)
    
    # 1. Verificar funcionalidad del bloqueador
    blocked_sites = test_blocker_functionality()
    
    # 2. Verificar archivo hosts
    hosts_entries = check_hosts_file()
    
    # 3. Limpiar DNS
    dns_flushed = flush_dns()
    
    # 4. Probar resolución DNS
    sites_to_test = ['youtube.com', 'www.youtube.com']
    
    print("\n🔍 PROBANDO RESOLUCIÓN DNS")
    print("=" * 50)
    
    for site in sites_to_test:
        test_dns_resolution(site)
    
    # 5. Resumen
    print("\n📊 RESUMEN")
    print("=" * 50)
    print(f"✅ Sitios en bloqueador: {len(blocked_sites)}")
    print(f"✅ Entradas en hosts: {len(hosts_entries)}")
    print(f"✅ DNS limpiado: {dns_flushed}")
    
    # 6. Recomendaciones
    print("\n💡 RECOMENDACIONES")
    print("=" * 50)
    
    if not hosts_entries:
        print("❌ PROBLEMA: No hay entradas de YouTube en el archivo hosts")
        print("   Solución: Vuelve a agregar YouTube en el bloqueador")
    
    print("1. Cierra COMPLETAMENTE el navegador (todas las ventanas)")
    print("2. Espera 10 segundos")
    print("3. Vuelve a abrir el navegador")
    print("4. Intenta acceder a youtube.com")
    
    print("\n⚠️ Si sigue sin funcionar:")
    print("• Tu navegador puede usar DNS over HTTPS")
    print("• Deshabilita DNS over HTTPS en la configuración del navegador")
    print("• Chrome: chrome://flags/#dns-over-https")
    print("• Firefox: about:config → network.trr.mode = 5")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()