import os
import sys
import ctypes
import subprocess

def is_admin():
    """Verifica si se ejecuta con permisos de administrador"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def fix_hosts_file_directly():
    """Corrige el archivo hosts directamente"""
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    marker_start = "# === SIMPLE BLOCKER START ==="
    marker_end = "# === SIMPLE BLOCKER END ==="
    
    sites_to_block = [
        'youtube.com',
        'www.youtube.com'
    ]
    
    print(f"🔧 Corrigiendo archivo hosts directamente...")
    
    try:
        # Leer contenido actual
        with open(hosts_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"✅ Archivo hosts leído ({len(content)} caracteres)")
        
        # Remover sección anterior si existe
        start_idx = content.find(marker_start)
        end_idx = content.find(marker_end)
        
        if start_idx != -1 and end_idx != -1:
            print(f"🔄 Removiendo sección anterior")
            before = content[:start_idx].rstrip()
            after = content[end_idx + len(marker_end):].lstrip('\n')
            content = before + ('\n' if before else '') + after
        
        # Agregar nueva sección
        new_section = f"\n{marker_start}\n"
        for site in sites_to_block:
            new_section += f"127.0.0.1 {site}\n"
        new_section += f"{marker_end}\n"
        
        content += new_section
        
        print(f"📝 Agregando sección de bloqueo:")
        print(new_section)
        
        # Escribir archivo
        with open(hosts_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Archivo hosts actualizado")
        
        # Verificar
        with open(hosts_path, 'r', encoding='utf-8') as f:
            new_content = f.read()
        
        if "127.0.0.1 youtube.com" in new_content:
            print("✅ Verificación exitosa: YouTube está en el archivo hosts")
            return True
        else:
            print("❌ Verificación falló: YouTube NO está en el archivo hosts")
            return False
            
    except PermissionError:
        print("❌ Error de permisos. Ejecuta como administrador.")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def flush_dns():
    """Limpia la caché DNS"""
    print("🔄 Limpiando caché DNS...")
    try:
        result = subprocess.run(['ipconfig', '/flushdns'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Caché DNS limpiada")
            return True
        else:
            print(f"❌ Error limpiando DNS: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_blocking():
    """Prueba si el bloqueo funciona"""
    print("🧪 Probando bloqueo...")
    try:
        result = subprocess.run(['nslookup', 'youtube.com'], capture_output=True, text=True, timeout=5)
        
        if '127.0.0.1' in result.stdout:
            print("✅ YouTube está bloqueado correctamente")
            return True
        else:
            print("❌ YouTube NO está bloqueado")
            print(f"Respuesta DNS: {result.stdout[:200]}...")
            return False
    except Exception as e:
        print(f"❌ Error probando: {e}")
        return False

def main():
    print("🛠️ CORRECCIÓN RÁPIDA DEL BLOQUEADOR")
    print("=" * 50)
    
    if not is_admin():
        print("❌ Se requieren permisos de administrador")
        print("🔄 Ejecuta este script como administrador")
        input("Presiona Enter para salir...")
        return
    
    print("✅ Ejecutándose con permisos de administrador")
    
    # 1. Corregir archivo hosts
    print("\n1️⃣ CORRIGIENDO ARCHIVO HOSTS")
    success = fix_hosts_file_directly()
    
    if not success:
        print("❌ No se pudo corregir el archivo hosts")
        input("Presiona Enter para salir...")
        return
    
    # 2. Limpiar DNS
    print("\n2️⃣ LIMPIANDO CACHÉ DNS")
    flush_dns()
    
    # 3. Probar bloqueo
    print("\n3️⃣ PROBANDO BLOQUEO")
    test_blocking()
    
    print("\n✅ PROCESO COMPLETADO")
    print("🔄 Cierra completamente tu navegador")
    print("🚀 Vuelve a abrir el navegador")
    print("🧪 Intenta acceder a youtube.com")
    
    print("\n⚠️ Si aún no funciona, tu navegador puede usar DNS over HTTPS")
    print("• Chrome: chrome://flags/#dns-over-https (deshabilitar)")
    print("• Firefox: about:config → network.trr.mode = 5")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()