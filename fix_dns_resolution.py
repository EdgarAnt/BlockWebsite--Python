import subprocess
import time
import socket
from pathlib import Path

def run_command(cmd, description):
    """Ejecuta un comando y muestra el resultado"""
    print(f"\n🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"   ✅ Éxito")
            if result.stdout.strip():
                print(f"   📄 Salida: {result.stdout.strip()[:200]}")
        else:
            print(f"   ❌ Error: {result.stderr.strip()[:200]}")
        return result.returncode == 0
    except Exception as e:
        print(f"   ❌ Excepción: {e}")
        return False

def check_hosts_file_syntax():
    """Verifica la sintaxis del archivo hosts"""
    print("\n📄 VERIFICANDO SINTAXIS DEL ARCHIVO HOSTS:")
    hosts_path = Path(r'C:\Windows\System32\drivers\etc\hosts')
    
    try:
        with open(hosts_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        flingster_entries = []
        for i, line in enumerate(lines, 1):
            if 'flingster' in line.lower() and not line.strip().startswith('#'):
                flingster_entries.append((i, line.strip()))
        
        print(f"   📊 Entradas de flingster encontradas: {len(flingster_entries)}")
        for line_num, content in flingster_entries:
            print(f"   Línea {line_num}: {content}")
            
            # Verificar formato
            parts = content.split()
            if len(parts) >= 2:
                ip, domain = parts[0], parts[1]
                if ip == '127.0.0.1' and 'flingster.com' in domain:
                    print(f"      ✅ Formato correcto")
                else:
                    print(f"      ⚠️  Formato sospechoso: IP={ip}, Dominio={domain}")
            else:
                print(f"      ❌ Formato incorrecto")
                
    except Exception as e:
        print(f"   ❌ Error: {e}")

def force_dns_refresh():
    """Fuerza una actualización completa del DNS"""
    print("\n🔄 FORZANDO ACTUALIZACIÓN COMPLETA DE DNS:")
    
    commands = [
        ("ipconfig /release", "Liberando configuración IP"),
        ("ipconfig /flushdns", "Limpiando caché DNS"),
        ("ipconfig /registerdns", "Re-registrando DNS"),
        ("ipconfig /renew", "Renovando configuración IP"),
        ("nbtstat -R", "Limpiando caché NetBIOS"),
        ("nbtstat -RR", "Re-registrando NetBIOS")
    ]
    
    for cmd, desc in commands:
        run_command(cmd, desc)
        time.sleep(2)  # Pausa entre comandos

def test_dns_resolution_methods():
    """Prueba diferentes métodos de resolución DNS"""
    print("\n🧪 PROBANDO DIFERENTES MÉTODOS DE RESOLUCIÓN:")
    
    domain = "flingster.com"
    
    # Método 1: socket.gethostbyname
    print(f"\n1️⃣ Python socket.gethostbyname('{domain}'):")
    try:
        ip = socket.gethostbyname(domain)
        print(f"   Resultado: {ip}")
        if ip == "127.0.0.1":
            print("   ✅ BLOQUEADO")
        else:
            print(f"   ❌ NO BLOQUEADO (IP real: {ip})")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Método 2: nslookup
    print(f"\n2️⃣ nslookup {domain}:")
    result = subprocess.run(['nslookup', domain], capture_output=True, text=True)
    print(f"   Salida completa:")
    for line in result.stdout.split('\n'):
        if line.strip():
            print(f"   {line}")
    
    # Método 3: ping
    print(f"\n3️⃣ ping {domain} (1 paquete):")
    result = subprocess.run(['ping', '-n', '1', domain], capture_output=True, text=True)
    if '127.0.0.1' in result.stdout:
        print("   ✅ BLOQUEADO (ping a 127.0.0.1)")
    elif 'no se pudo encontrar' in result.stdout.lower() or 'could not find' in result.stdout.lower():
        print("   ✅ BLOQUEADO (host no encontrado)")
    else:
        print("   ❌ NO BLOQUEADO")
        print(f"   📄 Salida: {result.stdout[:200]}")

def check_dns_servers():
    """Verifica qué servidores DNS está usando el sistema"""
    print("\n🌐 VERIFICANDO SERVIDORES DNS:")
    
    result = subprocess.run(['ipconfig', '/all'], capture_output=True, text=True)
    dns_lines = []
    for line in result.stdout.split('\n'):
        if 'DNS' in line and ('Servers' in line or 'Servidores' in line):
            dns_lines.append(line.strip())
        elif line.strip() and dns_lines and (line.startswith('   ') or line.startswith('\t')):
            dns_lines.append(line.strip())
    
    if dns_lines:
        print("   📋 Configuración DNS encontrada:")
        for line in dns_lines:
            print(f"   {line}")
    else:
        print("   ❓ No se pudo determinar la configuración DNS")

def main():
    print("🔧 DIAGNÓSTICO Y REPARACIÓN DE DNS PARA FLINGSTER.COM")
    print("=" * 60)
    
    # 1. Verificar archivo hosts
    check_hosts_file_syntax()
    
    # 2. Verificar servidores DNS
    check_dns_servers()
    
    # 3. Probar resolución actual
    print("\n📊 ESTADO ACTUAL:")
    test_dns_resolution_methods()
    
    # 4. Intentar reparar
    print("\n" + "=" * 40)
    print("🛠️ INTENTANDO REPARAR...")
    force_dns_refresh()
    
    # 5. Esperar y probar nuevamente
    print("\n⏳ Esperando 10 segundos para que los cambios surtan efecto...")
    time.sleep(10)
    
    print("\n📊 ESTADO DESPUÉS DE LA REPARACIÓN:")
    test_dns_resolution_methods()
    
    print("\n" + "=" * 60)
    print("💡 INSTRUCCIONES FINALES:")
    print("1. 🔄 Reinicia tu navegador COMPLETAMENTE")
    print("2. ⏳ Espera 30 segundos")
    print("3. 🌐 Abre una nueva ventana/pestaña")
    print("4. 🎯 Prueba acceder a https://flingster.com/")
    print("\n⚠️ Si aún no funciona:")
    print("• Reinicia tu computadora")
    print("• Verifica que no tengas VPN activa")
    print("• Prueba en modo incógnito")
    print("• Desactiva DNS over HTTPS en tu navegador")

if __name__ == "__main__":
    main()
    input("\nPresiona Enter para salir...")