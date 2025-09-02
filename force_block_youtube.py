import os
import sys
import ctypes
import subprocess
from website_blocker import SimpleWebsiteBlocker

def is_admin():
    """Verifica si se ejecuta con permisos de administrador"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Ejecuta el script con permisos de administrador"""
    if is_admin():
        return True
    else:
        print("❌ Se requieren permisos de administrador")
        print("🔄 Solicitando permisos elevados...")
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1
        )
        return False

def read_hosts_file():
    """Lee y muestra el contenido del archivo hosts"""
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    
    try:
        with open(hosts_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"\n📄 Contenido actual del archivo hosts ({len(content)} caracteres):")
        print("=" * 60)
        
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            if line.strip():  # Solo mostrar líneas no vacías
                print(f"{i:3d}: {line}")
        
        return content
    except Exception as e:
        print(f"❌ Error leyendo archivo hosts: {e}")
        return None

def force_write_hosts(sites_to_block):
    """Fuerza la escritura directa al archivo hosts"""
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    marker_start = "# === SIMPLE BLOCKER START ==="
    marker_end = "# === SIMPLE BLOCKER END ==="
    
    print(f"\n🔧 Forzando escritura directa al archivo hosts...")
    
    try:
        # Leer contenido actual
        with open(hosts_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"✅ Archivo hosts leído ({len(content)} caracteres)")
        
        # Remover sección anterior si existe
        start_idx = content.find(marker_start)
        end_idx = content.find(marker_end)
        
        if start_idx != -1 and end_idx != -1:
            print(f"🔄 Removiendo sección anterior (líneas {start_idx}-{end_idx})")
            before = content[:start_idx].rstrip()
            after = content[end_idx + len(marker_end):].lstrip('\n')
            content = before + ('\n' if before else '') + after
        
        # Agregar nueva sección
        new_section = f"\n{marker_start}\n"
        for site in sorted(sites_to_block):
            new_section += f"127.0.0.1 {site}\n"
        new_section += f"{marker_end}\n"
        
        content += new_section
        
        print(f"📝 Nueva sección a agregar:")
        print(new_section)
        
        # Escribir archivo
        with open(hosts_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Archivo hosts actualizado ({len(content)} caracteres)")
        
        # Verificar que se escribió correctamente
        with open(hosts_path, 'r', encoding='utf-8') as f:
            new_content = f.read()
        
        if marker_start in new_content and marker_end in new_content:
            print("✅ Verificación: Marcadores encontrados en el archivo")
            
            # Contar sitios bloqueados
            blocked_count = 0
            for site in sites_to_block:
                if f"127.0.0.1 {site}" in new_content:
                    blocked_count += 1
            
            print(f"✅ Verificación: {blocked_count}/{len(sites_to_block)} sitios encontrados")
            return True
        else:
            print("❌ Verificación: Marcadores NO encontrados")
            return False
            
    except PermissionError:
        print("❌ Error de permisos al escribir archivo hosts")
        return False
    except Exception as e:
        print(f"❌ Error escribiendo archivo hosts: {e}")
        return False

def flush_dns_verbose():
    """Limpia la caché DNS con output detallado"""
    print("\n🔄 Limpiando caché DNS...")
    try:
        result = subprocess.run(
            ['ipconfig', '/flushdns'], 
            capture_output=True, 
            text=True
        )
        
        print(f"Código de salida: {result.returncode}")
        if result.stdout:
            print(f"Salida: {result.stdout.strip()}")
        if result.stderr:
            print(f"Errores: {result.stderr.strip()}")
        
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error limpiando DNS: {e}")
        return False

def test_dns_after_block(sites):
    """Prueba la resolución DNS después del bloqueo"""
    print("\n🧪 Probando resolución DNS después del bloqueo...")
    
    for site in sites:
        print(f"\n🔍 Probando {site}...")
        try:
            result = subprocess.run(
                ['nslookup', site], 
                capture_output=True, 
                text=True, 
                timeout=5
            )
            
            if '127.0.0.1' in result.stdout:
                print(f"✅ {site}: Correctamente bloqueado")
            elif 'can\'t find' in result.stdout.lower() or 'no se puede encontrar' in result.stdout.lower():
                print(f"✅ {site}: Bloqueado (no se puede resolver)")
            else:
                print(f"❌ {site}: NO bloqueado")
                # Mostrar primeras líneas de la respuesta
                lines = result.stdout.strip().split('\n')[:3]
                for line in lines:
                    if line.strip():
                        print(f"   {line.strip()}")
        
        except subprocess.TimeoutExpired:
            print(f"✅ {site}: Timeout (posiblemente bloqueado)")
        except Exception as e:
            print(f"❌ {site}: Error en prueba: {e}")

def main():
    print("🚀 FORZAR BLOQUEO DE YOUTUBE")
    print("=" * 50)
    
    # Verificar permisos
    if not is_admin():
        return run_as_admin()
    
    print("✅ Ejecutándose con permisos de administrador")
    
    # Sitios a bloquear
    sites_to_block = [
        'youtube.com',
        'www.youtube.com',
        'm.youtube.com',
        'music.youtube.com'
    ]
    
    print(f"\n📋 Sitios a bloquear: {sites_to_block}")
    
    # 1. Mostrar estado actual
    print("\n1️⃣ ESTADO ACTUAL")
    print("=" * 30)
    current_content = read_hosts_file()
    
    # 2. Probar con el bloqueador normal
    print("\n2️⃣ PROBANDO BLOQUEADOR NORMAL")
    print("=" * 30)
    
    blocker = SimpleWebsiteBlocker()
    print(f"Sitios actualmente bloqueados: {blocker.get_blocked_sites()}")
    
    # Intentar agregar YouTube
    print("\n🔄 Agregando youtube.com...")
    success = blocker.add_site('youtube.com')
    print(f"Resultado: {success}")
    print(f"Sitios después de agregar: {blocker.get_blocked_sites()}")
    
    # 3. Si el bloqueador normal falla, forzar escritura directa
    if not blocker.get_blocked_sites() or 'youtube.com' not in blocker.get_blocked_sites():
        print("\n3️⃣ BLOQUEADOR NORMAL FALLÓ - FORZANDO ESCRITURA DIRECTA")
        print("=" * 30)
        
        success = force_write_hosts(sites_to_block)
        if not success:
            print("❌ Falló la escritura forzada")
            input("Presiona Enter para salir...")
            return
    
    # 4. Limpiar DNS
    print("\n4️⃣ LIMPIANDO CACHÉ DNS")
    print("=" * 30)
    flush_dns_verbose()
    
    # 5. Verificar archivo hosts final
    print("\n5️⃣ VERIFICACIÓN FINAL")
    print("=" * 30)
    final_content = read_hosts_file()
    
    # 6. Probar resolución DNS
    print("\n6️⃣ PRUEBA DE RESOLUCIÓN DNS")
    print("=" * 30)
    test_dns_after_block(['youtube.com', 'www.youtube.com'])
    
    # 7. Instrucciones finales
    print("\n7️⃣ INSTRUCCIONES FINALES")
    print("=" * 30)
    print("✅ Bloqueo aplicado")
    print("🔄 Cierra COMPLETAMENTE tu navegador")
    print("⏳ Espera 10 segundos")
    print("🚀 Vuelve a abrir el navegador")
    print("🧪 Intenta acceder a youtube.com")
    
    print("\n⚠️ Si aún no funciona:")
    print("• Deshabilita DNS over HTTPS en tu navegador")
    print("• Chrome: chrome://flags/#dns-over-https")
    print("• Firefox: about:config → network.trr.mode = 5")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()