import os
import subprocess
import sys
from website_blocker import SimpleWebsiteBlocker

def check_admin_rights():
    """Verifica si se ejecuta con permisos de administrador"""
    try:
        import ctypes
        if os.name == 'nt':  # Windows
            return ctypes.windll.shell32.IsUserAnAdmin()
        else:
            return os.geteuid() == 0
    except:
        return False

def read_hosts_file():
    """Lee el contenido del archivo hosts"""
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    try:
        with open(hosts_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        return content
    except PermissionError:
        print("❌ Error: No hay permisos para leer el archivo hosts")
        return None
    except Exception as e:
        print(f"❌ Error leyendo archivo hosts: {e}")
        return None

def analyze_hosts_content(content):
    """Analiza el contenido del archivo hosts"""
    if not content:
        return
    
    print("\n📋 ANÁLISIS DEL ARCHIVO HOSTS:")
    print("=" * 50)
    
    lines = content.split('\n')
    blocker_entries = []
    other_entries = []
    
    in_blocker_section = False
    
    for i, line in enumerate(lines, 1):
        line = line.strip()
        
        # Detectar sección del bloqueador
        if "# === SIMPLE WEBSITE BLOCKER START ===" in line:
            in_blocker_section = True
            print(f"✅ Encontrada marca de inicio del bloqueador en línea {i}")
            continue
        elif "# === SIMPLE WEBSITE BLOCKER END ===" in line:
            in_blocker_section = False
            print(f"✅ Encontrada marca de fin del bloqueador en línea {i}")
            continue
        
        # Analizar entradas de bloqueo
        if in_blocker_section and line and not line.startswith('#'):
            if '127.0.0.1' in line or '0.0.0.0' in line:
                site = line.split()[-1] if line.split() else ''
                blocker_entries.append((i, line, site))
                print(f"🚫 Entrada de bloqueo en línea {i}: {site}")
        
        # Otras entradas relevantes
        elif line and not line.startswith('#') and ('127.0.0.1' in line or '0.0.0.0' in line):
            other_entries.append((i, line))
    
    print(f"\n📊 RESUMEN:")
    print(f"   • Entradas del bloqueador: {len(blocker_entries)}")
    print(f"   • Otras entradas de bloqueo: {len(other_entries)}")
    
    if blocker_entries:
        print("\n🚫 SITIOS BLOQUEADOS ENCONTRADOS:")
        for line_num, entry, site in blocker_entries:
            print(f"   • {site} (línea {line_num})")
    
    if other_entries:
        print("\n⚠️ OTRAS ENTRADAS DE BLOQUEO:")
        for line_num, entry in other_entries:
            print(f"   • Línea {line_num}: {entry}")
    
    return blocker_entries

def test_dns_resolution(sites):
    """Prueba la resolución DNS de los sitios"""
    print("\n🔍 PRUEBA DE RESOLUCIÓN DNS:")
    print("=" * 50)
    
    for site in sites:
        try:
            # Usar nslookup para verificar resolución
            result = subprocess.run(
                ['nslookup', site], 
                capture_output=True, 
                text=True, 
                timeout=5
            )
            
            if '127.0.0.1' in result.stdout or '0.0.0.0' in result.stdout:
                print(f"✅ {site}: Correctamente bloqueado (resuelve a localhost)")
            else:
                print(f"❌ {site}: NO bloqueado (resuelve a IP real)")
                print(f"   Salida: {result.stdout.strip()[:100]}...")
                
        except subprocess.TimeoutExpired:
            print(f"⏱️ {site}: Timeout en resolución DNS")
        except Exception as e:
            print(f"❌ {site}: Error en prueba DNS: {e}")

def flush_dns():
    """Limpia la caché DNS"""
    print("\n🔄 LIMPIANDO CACHÉ DNS...")
    try:
        result = subprocess.run(
            ['ipconfig', '/flushdns'], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            print("✅ Caché DNS limpiada correctamente")
        else:
            print(f"❌ Error limpiando DNS: {result.stderr}")
    except Exception as e:
        print(f"❌ Error ejecutando flush DNS: {e}")

def main():
    print("🔍 DIAGNÓSTICO DE BLOQUEO DE SITIOS WEB")
    print("=" * 60)
    
    # Verificar permisos
    is_admin = check_admin_rights()
    print(f"👤 Permisos de administrador: {'✅ SÍ' if is_admin else '❌ NO'}")
    
    if not is_admin:
        print("\n⚠️ ADVERTENCIA: Se requieren permisos de administrador para")
        print("   un diagnóstico completo y para limpiar la caché DNS.")
        print("   Ejecuta este script como administrador para mejores resultados.")
    
    # Verificar bloqueador
    print("\n🔧 Verificando estado del bloqueador...")
    blocker = SimpleWebsiteBlocker()
    blocked_sites = blocker.get_blocked_sites()
    
    print(f"📋 Sitios en la configuración del bloqueador: {len(blocked_sites)}")
    for site in blocked_sites:
        print(f"   • {site}")
    
    # Leer archivo hosts
    print("\n📁 Leyendo archivo hosts...")
    hosts_content = read_hosts_file()
    
    if hosts_content:
        blocker_entries = analyze_hosts_content(hosts_content)
        
        # Verificar consistencia
        hosts_sites = [entry[2] for entry in blocker_entries] if blocker_entries else []
        
        print("\n🔍 VERIFICACIÓN DE CONSISTENCIA:")
        print("=" * 50)
        
        missing_in_hosts = [site for site in blocked_sites if site not in hosts_sites and f"www.{site}" not in hosts_sites]
        extra_in_hosts = [site for site in hosts_sites if site.replace('www.', '') not in blocked_sites]
        
        if not missing_in_hosts and not extra_in_hosts:
            print("✅ Configuración consistente entre bloqueador y archivo hosts")
        else:
            if missing_in_hosts:
                print(f"❌ Sitios faltantes en hosts: {missing_in_hosts}")
            if extra_in_hosts:
                print(f"⚠️ Sitios extra en hosts: {extra_in_hosts}")
        
        # Probar resolución DNS
        if blocked_sites:
            test_dns_resolution(blocked_sites)
        
        # Limpiar DNS si es administrador
        if is_admin:
            flush_dns()
            print("\n💡 Después de limpiar DNS, cierra y reabre tu navegador.")
        else:
            print("\n💡 Para limpiar la caché DNS, ejecuta como administrador:")
            print("   ipconfig /flushdns")
    
    print("\n🔧 RECOMENDACIONES:")
    print("=" * 50)
    print("1. Asegúrate de ejecutar la aplicación como administrador")
    print("2. Después de bloquear/desbloquear, limpia la caché DNS")
    print("3. Cierra completamente el navegador y vuelve a abrirlo")
    print("4. Verifica que no haya otros programas modificando el archivo hosts")
    print("5. Algunos navegadores pueden usar DNS over HTTPS que ignora el archivo hosts")
    
    input("\nPresiona Enter para continuar...")

if __name__ == "__main__":
    main()