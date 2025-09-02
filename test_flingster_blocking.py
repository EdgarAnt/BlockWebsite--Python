import subprocess
import socket
from website_blocker import SimpleWebsiteBlocker

def test_dns_resolution(domain):
    """Prueba la resolución DNS de un dominio"""
    print(f"\n🔍 Probando resolución DNS para {domain}...")
    try:
        ip = socket.gethostbyname(domain)
        print(f"   Resuelve a: {ip}")
        if ip == "127.0.0.1":
            print("   ✅ BLOQUEADO (resuelve a localhost)")
            return True
        else:
            print(f"   ❌ NO BLOQUEADO (resuelve a IP real: {ip})")
            return False
    except socket.gaierror as e:
        print(f"   ❌ Error de resolución: {e}")
        return False

def flush_dns():
    """Limpia la caché DNS"""
    print("\n🔄 Limpiando caché DNS...")
    try:
        result = subprocess.run(['ipconfig', '/flushdns'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Caché DNS limpiada")
            return True
        else:
            print(f"❌ Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_flingster_blocking():
    """Prueba específicamente el bloqueo de flingster.com"""
    print("🧪 DIAGNÓSTICO DE BLOQUEO DE FLINGSTER.COM")
    print("=" * 50)
    
    blocker = SimpleWebsiteBlocker()
    
    # 1. Verificar sitios actualmente bloqueados
    blocked_sites = blocker.get_blocked_sites()
    print(f"\n📋 Sitios bloqueados actualmente: {len(blocked_sites)}")
    for site in blocked_sites:
        print(f"   • {site}")
    
    # 2. Verificar si flingster está en la lista
    flingster_variants = ['flingster.com', 'www.flingster.com']
    flingster_blocked = any(variant in blocked_sites for variant in flingster_variants)
    print(f"\n🎯 ¿Flingster en lista de bloqueados? {flingster_blocked}")
    
    # 3. Probar clean_url con flingster
    test_urls = [
        'https://flingster.com/',
        'flingster.com',
        'www.flingster.com',
        'https://www.flingster.com/'
    ]
    
    print("\n🧹 Probando limpieza de URLs:")
    for url in test_urls:
        cleaned = blocker.clean_url(url)
        print(f"   '{url}' → '{cleaned}'")
    
    # 4. Agregar flingster si no está bloqueado
    if not flingster_blocked:
        print("\n➕ Agregando flingster.com al bloqueo...")
        success = blocker.add_site('https://flingster.com/')
        print(f"   Resultado: {'✅ Éxito' if success else '❌ Falló'}")
        
        # Verificar nuevamente
        blocked_sites = blocker.get_blocked_sites()
        flingster_blocked = any('flingster.com' in site for site in blocked_sites)
        print(f"   ¿Ahora está bloqueado? {flingster_blocked}")
    
    # 5. Limpiar DNS
    flush_dns()
    
    # 6. Probar resolución DNS
    print("\n🌐 Probando resolución DNS:")
    for variant in flingster_variants:
        test_dns_resolution(variant)
    
    # 7. Comparar con pornhub (que funciona)
    print("\n🔍 Comparando con pornhub.com (que SÍ funciona):")
    pornhub_variants = ['pornhub.com', 'www.pornhub.com']
    for variant in pornhub_variants:
        if variant in blocked_sites:
            test_dns_resolution(variant)
    
    print("\n💡 RECOMENDACIONES:")
    print("=" * 50)
    print("1. Cierra COMPLETAMENTE tu navegador")
    print("2. Espera 10 segundos")
    print("3. Vuelve a abrir el navegador")
    print("4. Prueba acceder a flingster.com")
    print("\n⚠️ Si sigue sin funcionar:")
    print("• Deshabilita DNS over HTTPS en tu navegador")
    print("• Verifica que no uses VPN o proxy")
    print("• Algunos navegadores cachean DNS por más tiempo")

if __name__ == "__main__":
    test_flingster_blocking()
    input("\nPresiona Enter para salir...")