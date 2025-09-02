#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import secrets
import string
import smtplib
import json
import os
import requests
import urllib.parse
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from tkinter import messagebox

class FriendModeManager:
    def __init__(self):
        self.config_file = 'friend_mode_config.json'
        self.load_config()
    
    def load_config(self):
        """Cargar configuración del modo amigo"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            self.config = {
                'friend_email': '',
                'sender_email': '',
                'sender_password': '',
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'alternative_method': 'temp_email',  # 'email', 'temp_email', 'webhook', 'note'
                'note_service': 'pastebin',  # Para notas temporales
                'temp_email_service': 'emailjs',  # 'emailjs', 'formspree', 'netlify'
                'webhook_url': '',  # Para servicios webhook
                'use_personal_gmail': False  # Si usar Gmail personal o alternativas
            }
            self.save_config()
    
    def save_config(self):
        """Guardar configuración del modo amigo"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def generate_secure_password(self, length=12):
        """Generar contraseña segura aleatoria"""
        # Usar caracteres seguros pero fáciles de leer
        characters = string.ascii_letters + string.digits
        # Evitar caracteres confusos como 0, O, l, I
        safe_chars = ''.join(c for c in characters if c not in '0Ol1I')
        
        password = ''.join(secrets.choice(safe_chars) for _ in range(length))
        return password
    
    def send_password_via_email(self, password, site_name, duration_minutes):
        """Enviar contraseña por Gmail"""
        try:
            if not self.config['friend_email'] or not self.config['sender_email']:
                raise ValueError("Configuración de email incompleta")
            
            # Crear mensaje
            msg = MIMEMultipart()
            msg['From'] = self.config['sender_email']
            msg['To'] = self.config['friend_email']
            msg['Subject'] = f"🔒 Contraseña de Desbloqueo - {site_name}"
            
            # Cuerpo del mensaje
            body = f"""
¡Hola!

Tu amigo ha bloqueado el sitio web: {site_name}
Duración del bloqueo: {duration_minutes} minutos

Contraseña para desbloquear: {password}

⚠️ IMPORTANTE:
- Solo comparte esta contraseña si realmente es necesario
- El bloqueo es para ayudar con la productividad
- Esta contraseña es temporal y única

Generado automáticamente el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}

🤝 Modo Amigo - Bloqueador de Sitios Web
            """
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # Enviar email
            server = smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port'])
            server.starttls()
            server.login(self.config['sender_email'], self.config['sender_password'])
            text = msg.as_string()
            server.sendmail(self.config['sender_email'], self.config['friend_email'], text)
            server.quit()
            
            return True, "Email enviado exitosamente"
            
        except Exception as e:
            return False, f"Error al enviar email: {str(e)}"
    
    def send_via_temp_email_service(self, password, site_name, duration_minutes):
        """Enviar usando servicios de email temporales/gratuitos"""
        try:
            service = self.config.get('temp_email_service', 'emailjs')
            
            if service == 'formspree':
                return self.send_via_formspree(password, site_name, duration_minutes)
            elif service == 'netlify':
                return self.send_via_netlify_forms(password, site_name, duration_minutes)
            else:
                # Método por defecto: crear enlace mailto
                return self.create_mailto_link(password, site_name, duration_minutes)
                
        except Exception as e:
            return False, f"Error con servicio temporal: {str(e)}"
    
    def send_via_formspree(self, password, site_name, duration_minutes):
        """Enviar usando Formspree (servicio gratuito)"""
        try:
            # Formspree permite enviar emails sin configuración SMTP
            # Necesitarías registrarte en formspree.io y obtener un endpoint
            formspree_endpoint = "https://formspree.io/f/YOUR_FORM_ID"  # Usuario debe configurar
            
            email_data = {
                'email': self.config['friend_email'],
                'subject': f'🔒 Contraseña de Desbloqueo - {site_name}',
                'message': f"""
¡Hola!

Tu amigo ha bloqueado el sitio web: {site_name}
Duración del bloqueo: {duration_minutes} minutos

Contraseña para desbloquear: {password}

⚠️ IMPORTANTE:
- Solo comparte esta contraseña si realmente es necesario
- El bloqueo es para ayudar con la productividad
- Esta contraseña es temporal y única

Generado automáticamente el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}

🤝 Modo Amigo - Bloqueador de Sitios Web
                """
            }
            
            # Por ahora, crear archivo local con instrucciones
            return self.create_email_instructions(password, site_name, duration_minutes, 'formspree')
            
        except Exception as e:
            return False, f"Error con Formspree: {str(e)}"
    
    def create_mailto_link(self, password, site_name, duration_minutes):
        """Crear enlace mailto que abre automáticamente el cliente de email del usuario"""
        try:
            import webbrowser
            
            subject = f"🔒 Contraseña de Desbloqueo - {site_name}"
            body = f"""
¡Hola!

Tu amigo ha bloqueado el sitio web: {site_name}
Duración del bloqueo: {duration_minutes} minutos

Contraseña para desbloquear: {password}

⚠️ IMPORTANTE:
- Solo comparte esta contraseña si realmente es necesario
- El bloqueo es para ayudar con la productividad
- Esta contraseña es temporal y única

Generado automáticamente el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}

🤝 Modo Amigo - Bloqueador de Sitios Web
            """
            
            # Codificar para URL
            encoded_subject = urllib.parse.quote(subject)
            encoded_body = urllib.parse.quote(body)
            
            mailto_link = f"mailto:{self.config['friend_email']}?subject={encoded_subject}&body={encoded_body}"
            
            # Abrir automáticamente el enlace mailto en el navegador
            try:
                webbrowser.open(mailto_link)
                self.show_mailto_popup(True, site_name)
                success_msg = f"✅ Se ha abierto tu cliente de email automáticamente\n\n📧 Destinatario: {self.config['friend_email']}\n🔑 Contraseña: {password}"
            except Exception as e:
                self.show_mailto_popup(False, site_name, str(e))
                success_msg = f"⚠️ No se pudo abrir automáticamente el email\n\nError: {str(e)}\n\n📧 Destinatario: {self.config['friend_email']}\n🔑 Contraseña: {password}"
            
            return True, success_msg
            
        except Exception as e:
            return False, f"Error creando enlace mailto: {str(e)}"
    
    def create_email_instructions(self, password, site_name, duration_minutes, service_type):
        """Crear archivo con instrucciones para enviar email manualmente"""
        try:
            instructions_file = f"send_password_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(instructions_file, 'w', encoding='utf-8') as f:
                f.write(f"""
📧 ENVÍA ESTA CONTRASEÑA A TU AMIGO
==================================

Para: {self.config['friend_email']}
Asunto: 🔒 Contraseña de Desbloqueo - {site_name}

Mensaje:
--------
¡Hola!

Tu amigo ha bloqueado el sitio web: {site_name}
Duración del bloqueo: {duration_minutes} minutos

Contraseña para desbloquear: {password}

⚠️ IMPORTANTE:
- Solo comparte esta contraseña si realmente es necesario
- El bloqueo es para ayudar con la productividad
- Esta contraseña es temporal y única

Generado automáticamente el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}

🤝 Modo Amigo - Bloqueador de Sitios Web
--------

📱 OPCIONES PARA ENVIAR:
1. Copia y pega en tu Gmail/Outlook
2. Envía por WhatsApp: Solo la contraseña "{password}"
3. Mensaje de texto (SMS)
4. Telegram/Discord
5. Cualquier app de mensajería

💡 CONSEJO: La forma más rápida es WhatsApp!
                """)
            
            return True, f"Instrucciones guardadas en: {instructions_file}"
            
        except Exception as e:
            return False, f"Error creando instrucciones: {str(e)}"
    
    def create_temp_note(self, password, site_name, duration_minutes=None):
        """Crear nota temporal (alternativa al email)"""
        try:
            # Crear contenido de la nota
            duration_text = f"Duración: {duration_minutes} minutos\n" if duration_minutes else "Duración: Permanente (solo contraseña)\n"
            note_content = f"""
Contraseña de Desbloqueo
========================

{duration_text}Contraseña: {password}

Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
            """
            
            # Aquí podrías integrar con servicios como:
            # - Pastebin con expiración
            # - PrivateBin
            # - Hastebin
            # Por ahora, guardar localmente como respaldo
            
            temp_file = f"temp_password_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(note_content)
            
            return True, f"Nota temporal creada: {temp_file}"
            
        except Exception as e:
            return False, f"Error al crear nota: {str(e)}"
    
    def send_password_to_friend(self, password, site_name, duration_minutes=None):
        """Enviar contraseña al amigo usando el método configurado"""
        method = self.config.get('alternative_method', 'instructions')
        
        if method == 'personal_gmail':
            # Usar Gmail personal si está configurado
            if self.config.get('sender_email') and self.config.get('sender_password'):
                return self.send_password_via_email(password, site_name, duration_minutes)
            else:
                return False, "Gmail personal no está configurado correctamente"
        elif method == 'mailto':
            return self.create_mailto_link(password, site_name, duration_minutes)
        elif method == 'note':
            return self.create_temp_note(password, site_name, duration_minutes)
        elif method == 'instructions':
            return self.create_email_instructions(password, site_name, duration_minutes, 'manual')
        else:
            return False, f"Método no reconocido: {method}"
    
    def setup_friend_mode(self, site_name, duration_minutes, friend_email=None):
        """Configurar y activar modo amigo para un sitio"""
        try:
            # Generar contraseña única
            password = self.generate_secure_password()
            
            # Actualizar email del amigo si se proporciona
            if friend_email:
                self.config['friend_email'] = friend_email
                self.save_config()
            
            # Usar el nuevo método unificado de envío
            success, message = self.send_password_to_friend(password, site_name, duration_minutes)
            
            if success:
                return {
                    'success': True,
                    'password': password,
                    'message': message,
                    'expires_at': datetime.now() + timedelta(minutes=duration_minutes)
                }
            else:
                return {
                    'success': False,
                    'message': message
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f"Error en modo amigo: {str(e)}"
            }
    
    def validate_friend_password(self, entered_password, correct_password):
        """Validar contraseña ingresada por el amigo"""
        return entered_password.strip() == correct_password.strip()
    
    def configure_email_settings(self, sender_email, sender_password, friend_email):
        """Configurar ajustes de email"""
        self.config['sender_email'] = sender_email
        self.config['sender_password'] = sender_password
        self.config['friend_email'] = friend_email
        self.save_config()
        return True
    
    def get_friend_email(self):
        """Obtener email del amigo configurado"""
        return self.config.get('friend_email', '')
    
    def set_friend_email(self, email):
        """Configurar email del amigo"""
        self.config['friend_email'] = email
        self.save_config()
    
    def generate_password(self, length=8):
        """Generar contraseña más simple para el modo amigo"""
        return self.generate_secure_password(length)
    
    def show_mailto_popup(self, success, site_name, error_msg=None):
        """Mostrar popup personalizado para el envío de email mediante mailto"""
        try:
            if success:
                title = "📧 Email Abierto Automáticamente"
                message = f"✅ Se ha abierto tu cliente de email predeterminado\n\n📝 Sitio bloqueado: {site_name}\n📧 Destinatario: {self.config.get('friend_email', 'No configurado')}\n\n💡 El mensaje ya está listo para enviar.\n¡Solo haz clic en 'Enviar' en tu cliente de email!"
            else:
                title = "⚠️ Error al Abrir Email"
                message = f"No se pudo abrir automáticamente el cliente de email.\n\n📝 Sitio: {site_name}\n❌ Error: {error_msg}\n\n💡 Revisa el archivo de instrucciones que se ha creado\npara enviar la contraseña manualmente."
            
            messagebox.showinfo(title, message)
        except Exception as e:
            print(f"Error mostrando popup: {e}")
    
    def send_password_email(self, site_name, password):
        """Enviar contraseña por email de forma simplificada"""
        try:
            success, message = self.send_password_via_email(password, site_name, 0)
            return success
        except Exception as e:
            print(f"Error enviando email: {e}")
            return False