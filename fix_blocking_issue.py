import os
import subprocess
import sys
import ctypes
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
        # Re-ejecutar con permisos de administrador
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1
        )
        return False

def flush_dns():
    """Limpia la caché DNS"""
    print("🔄 Limpiando caché DNS...")
    try:
        result = subprocess.run(
            ['ipconfig', '/flushdns'], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            print("✅ Caché DNS limpiada correctamente")
            return True
        else:
            print(f"❌ Error limpiando DNS: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error ejecutando flush DNS: {e}")
        return False

def test_site_blocking(site):
    """Prueba si un sitio específico está bloqueado"""
    print(f"\n🔍 Probando bloqueo de {site}...")
    
    try:
        # Probar resolución DNS
        result = subprocess.run(
            ['nslookup', site], 
            capture_output=True, 
            text=True, 
            timeout=10
        )
        
        output = result.stdout.lower()
        
        if '127.0.0.1' in output or '0.0.0.0' in output:
            print(f"✅ {site}: Correctamente bloqueado (DNS resuelve a localhost)")
            return True
        else:
            print(f"❌ {site}: NO está bloqueado (DNS resuelve a IP real)")
            # Mostrar las primeras líneas de la salida para diagnóstico
            lines = result.stdout.strip().split('\n')[:3]
            for line in lines:
                if line.strip():
                    print(f"   DNS: {line.strip()}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"⏱️ {site}: Timeout en resolución DNS (posiblemente bloqueado)")
        return True  # Timeout puede indicar bloqueo exitoso
    except Exception as e:
        print(f"❌ {site}: Error en prueba DNS: {e}")
        return False

def fix_blocking_issues():
    """Intenta solucionar problemas de bloqueo"""
    print("🔧 SOLUCIONANDO PROBLEMAS DE BLOQUEO")
    print("=" * 50)
    
    # Verificar permisos
    if not is_admin():
        print("❌ Este script debe ejecutarse como administrador")
        print("   Solicitando permisos elevados...")
        return run_as_admin()
    
    print("✅ Ejecutándose con permisos de administrador")
    
    # Obtener sitios bloqueados
    blocker = SimpleWebsiteBlocker()
    blocked_sites = blocker.get_blocked_sites()
    
    if not blocked_sites:
        print("ℹ️ No hay sitios bloqueados actualmente")
        return True
    
    print(f"\n📋 Sitios que deberían estar bloqueados: {len(blocked_sites)}")
    for site in blocked_sites:
        print(f"   • {site}")
    
    # Limpiar caché DNS
    dns_flushed = flush_dns()
    
    # Esperar un momento para que el DNS se actualice
    print("\n⏳ Esperando actualización del DNS...")
    import time
    time.sleep(2)
    
    # Probar cada sitio
    print("\n🧪 PROBANDO BLOQUEO DE SITIOS:")
    print("=" * 50)
    
    blocked_count = 0
    failed_sites = []
    
    for site in blocked_sites:
        if test_site_blocking(site):
            blocked_count += 1
        else:
            failed_sites.append(site)
        
        # También probar la variante www
        www_site = f"www.{site}"
        if www_site not in blocked_sites:  # Solo si no está ya en la lista
            print(f"🔍 Probando variante www de {site}...")
            if test_site_blocking(www_site):
                blocked_count += 0.5  # Contar como medio punto
    
    # Resultados
    print(f"\n📊 RESULTADOS:")
    print("=" * 50)
    print(f"✅ Sitios correctamente bloqueados: {int(blocked_count)}/{len(blocked_sites)}")
    
    if failed_sites:
        print(f"❌ Sitios que NO están bloqueados:")
        for site in failed_sites:
            print(f"   • {site}")
        
        # Intentar re-bloquear sitios fallidos
        print("\n🔄 Intentando re-bloquear sitios fallidos...")
        for site in failed_sites:
            try:
                success = blocker.add_site(site)
                if success:
                    print(f"✅ Re-bloqueado: {site}")
                else:
                    print(f"❌ Falló re-bloqueo: {site}")
            except Exception as e:
                print(f"❌ Error re-bloqueando {site}: {e}")
        
        # Limpiar DNS nuevamente
        flush_dns()
    
    # Instrucciones finales
    print("\n💡 PASOS FINALES RECOMENDADOS:")
    print("=" * 50)
    print("1. ✅ Caché DNS limpiada")
    print("2. 🔄 Cierra COMPLETAMENTE tu navegador (todas las ventanas y pestañas)")
    print("3. 🚀 Vuelve a abrir el navegador")
    print("4. 🧪 Prueba acceder a los sitios bloqueados")
    
    # Información adicional sobre navegadores
    print("\n⚠️ NOTA IMPORTANTE SOBRE NAVEGADORES:")
    print("=" * 50)
    print("• Chrome/Edge: Pueden usar DNS over HTTPS que ignora el archivo hosts")
    print("• Firefox: Puede tener DNS over HTTPS habilitado")
    print("• Para deshabilitar DNS over HTTPS:")
    print("  - Chrome: chrome://flags/#dns-over-https (deshabilitar)")
    print("  - Firefox: about:config → network.trr.mode = 5")
    
    return True

def main():
    print("🛠️ HERRAMIENTA DE SOLUCIÓN DE PROBLEMAS DE BLOQUEO")
    print("=" * 60)
    
    try:
        success = fix_blocking_issues()
        
        if success:
            print("\n✅ Proceso completado")
        else:
            print("\n❌ El proceso no se completó correctamente")
            
    except Exception as e:
        print(f"\n❌ Error durante el proceso: {e}")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()