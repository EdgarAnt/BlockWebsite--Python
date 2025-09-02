import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os
from website_blocker import SimpleWebsiteBlocker
from strict_mode import StrictModeManager
from friend_mode import FriendModeManager
import threading
from datetime import datetime, timedelta

class ModeSelector:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Bloqueador de Sitios Web - Selección de Modo")
        self.root.geometry("700x450")
        self.root.configure(bg='#f0f0f0')
        
        # Centrar la ventana
        self.center_window()
        
        self.setup_ui()
        
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def setup_ui(self):
        # Título principal
        title_frame = tk.Frame(self.root, bg='#f0f0f0')
        title_frame.pack(pady=30)
        
        title_label = tk.Label(
            title_frame,
            text="🚫 Bloqueador de Sitios Web",
            font=('Arial', 24, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Selecciona el modo de bloqueo que deseas usar",
            font=('Arial', 12),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        subtitle_label.pack(pady=(10, 0))
        
        # Frame para los modos
        modes_frame = tk.Frame(self.root, bg='#f0f0f0')
        modes_frame.pack(pady=30)
        
        # Container para los botones
        buttons_container = tk.Frame(modes_frame, bg='#f0f0f0')
        buttons_container.pack()
        
        # Botón Modo Normal
        normal_frame = tk.Frame(buttons_container, bg='#ffffff', relief='solid', bd=1, width=200, height=180)
        normal_frame.pack(side='left', padx=(0, 10))
        normal_frame.pack_propagate(False)
        
        # Header del modo normal
        normal_header = tk.Frame(normal_frame, bg='#3498db', height=50)
        normal_header.pack(fill='x')
        normal_header.pack_propagate(False)
        
        normal_icon_title = tk.Label(
            normal_header,
            text="📊 MODO NORMAL",
            font=('Arial', 13, 'bold'),
            bg='#3498db',
            fg='white'
        )
        normal_icon_title.pack(expand=True)
        
        # Contenido del modo normal
        normal_content = tk.Frame(normal_frame, bg='#ffffff')
        normal_content.pack(fill='both', expand=True, padx=10, pady=10)
        
        normal_desc = tk.Label(
            normal_content,
            text="✓ Bloqueo inmediato\n✓ Desbloqueo simple\n✓ Uso diario",
            font=('Arial', 10),
            bg='#ffffff',
            fg='#2c3e50',
            justify='left'
        )
        normal_desc.pack(anchor='w')
        
        normal_button = tk.Button(
            normal_content,
            text="Seleccionar",
            font=('Arial', 10, 'bold'),
            bg='#3498db',
            fg='white',
            activebackground='#2980b9',
            activeforeground='white',
            relief='flat',
            cursor='hand2',
            command=self.open_normal_mode,
            width=10,
            height=2,
            highlightthickness=0,
            bd=0
        )
        normal_button.pack(pady=(10, 0))
        
        # Botón Modo Amigo
        friend_frame = tk.Frame(buttons_container, bg='#ffffff', relief='solid', bd=1, width=200, height=180)
        friend_frame.pack(side='left', padx=(0, 10))
        friend_frame.pack_propagate(False)
        
        # Header del modo amigo
        friend_header = tk.Frame(friend_frame, bg='#9b59b6', height=50)
        friend_header.pack(fill='x')
        friend_header.pack_propagate(False)
        
        friend_icon_title = tk.Label(
            friend_header,
            text="🤝 MODO AMIGO",
            font=('Arial', 13, 'bold'),
            bg='#9b59b6',
            fg='white'
        )
        friend_icon_title.pack(expand=True)
        
        # Contenido del modo amigo
        friend_content = tk.Frame(friend_frame, bg='#ffffff')
        friend_content.pack(fill='both', expand=True, padx=10, pady=10)
        
        friend_desc = tk.Label(
            friend_content,
            text="✓ Contraseña a amigo\n✓ Envío por mensaje\n✓ Control externo",
            font=('Arial', 10),
            bg='#ffffff',
            fg='#2c3e50',
            justify='left'
        )
        friend_desc.pack(anchor='w')
        
        friend_button = tk.Button(
            friend_content,
            text="Seleccionar",
            font=('Arial', 10, 'bold'),
            bg='#9b59b6',
            fg='white',
            activebackground='#8e44ad',
            activeforeground='white',
            relief='flat',
            cursor='hand2',
            command=self.open_friend_mode,
            width=10,
            height=2,
            highlightthickness=0,
            bd=0
        )
        friend_button.pack(pady=(10, 0))
        
        # Botón Modo Estricto
        strict_frame = tk.Frame(buttons_container, bg='#ffffff', relief='solid', bd=1, width=200, height=180)
        strict_frame.pack(side='left')
        strict_frame.pack_propagate(False)
        
        # Header del modo estricto
        strict_header = tk.Frame(strict_frame, bg='#e74c3c', height=50)
        strict_header.pack(fill='x')
        strict_header.pack_propagate(False)
        
        strict_icon_title = tk.Label(
            strict_header,
            text="🔐 MODO ESTRICTO",
            font=('Arial', 13, 'bold'),
            bg='#e74c3c',
            fg='white'
        )
        strict_icon_title.pack(expand=True)
        
        # Contenido del modo estricto
        strict_content = tk.Frame(strict_frame, bg='#ffffff')
        strict_content.pack(fill='both', expand=True, padx=10, pady=10)
        
        strict_desc = tk.Label(
            strict_content,
            text="✓ Temporizador\n✓ Contraseña requerida\n✓ Autocontrol",
            font=('Arial', 10),
            bg='#ffffff',
            fg='#2c3e50',
            justify='left'
        )
        strict_desc.pack(anchor='w')
        
        strict_button = tk.Button(
            strict_content,
            text="Seleccionar",
            font=('Arial', 10, 'bold'),
            bg='#e74c3c',
            fg='white',
            activebackground='#c0392b',
            activeforeground='white',
            relief='flat',
            cursor='hand2',
            command=self.open_strict_mode,
            width=10,
            height=2,
            highlightthickness=0,
            bd=0
        )
        strict_button.pack(pady=(10, 0))
        
        # Imagen del pulpo
        try:
            image_path = os.path.join(os.path.dirname(__file__), 'assets', 'takopipng.png')
            if os.path.exists(image_path):
                from PIL import Image, ImageTk
                # Cargar y redimensionar la imagen
                pil_image = Image.open(image_path)
                pil_image = pil_image.resize((150, 150), Image.Resampling.LANCZOS)
                self.octopus_image = ImageTk.PhotoImage(pil_image)
                
                # Frame para la imagen
                image_frame = tk.Frame(self.root, bg='#f0f0f0')
                image_frame.pack(pady=20)
                
                # Label con la imagen
                image_label = tk.Label(
                    image_frame,
                    image=self.octopus_image,
                    bg='#f0f0f0'
                )
                image_label.pack()
        except ImportError:
            # Si PIL no está disponible, mostrar un emoji
            emoji_frame = tk.Frame(self.root, bg='#f0f0f0')
            emoji_frame.pack(pady=20)
            
            emoji_label = tk.Label(
                emoji_frame,
                text="🐙",
                font=('Arial', 48),
                bg='#f0f0f0'
            )
            emoji_label.pack()
        except Exception:
            # Si hay algún error, no mostrar nada
            pass
        
        # Información adicional
        info_frame = tk.Frame(self.root, bg='#f0f0f0')
        info_frame.pack(pady=20)
        
        info_label = tk.Label(
            info_frame,
            text="⚠️ Recuerda ejecutar como administrador para que funcione correctamente",
            font=('Arial', 10, 'italic'),
            bg='#f0f0f0',
            fg='#e67e22'
        )
        info_label.pack()
        
    def check_admin_rights(self):
        """Verifica si se está ejecutando como administrador"""
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
            
    def open_normal_mode(self):
        """Abre la interfaz del modo normal"""
        if not self.check_admin_rights():
            messagebox.showwarning(
                "Permisos de Administrador",
                "Para que el bloqueo funcione correctamente, necesitas ejecutar la aplicación como administrador.\n\n"
                "Cierra la aplicación y ejecútala como administrador."
            )
            return
            
        self.root.destroy()
        app = NormalModeGUI()
        app.run()
        
    def open_strict_mode(self):
        """Abre la interfaz del modo estricto"""
        if not self.check_admin_rights():
            messagebox.showwarning(
                "Permisos de Administrador",
                "Para que el bloqueo funcione correctamente, necesitas ejecutar la aplicación como administrador.\n\n"
                "Cierra la aplicación y ejecútala como administrador."
            )
            return
            
        self.root.destroy()
        app = StrictModeGUI()
        app.run()
        
    def open_friend_mode(self):
        """Abre la interfaz del modo amigo"""
        if not self.check_admin_rights():
            messagebox.showwarning(
                "Permisos de Administrador",
                "Para que el bloqueo funcione correctamente, necesitas ejecutar la aplicación como administrador.\n\n"
                "Cierra la aplicación y ejecútala como administrador."
            )
            return
            
        self.root.destroy()
        app = FriendModeGUI()
        app.run()
        
    def run(self):
        self.root.mainloop()

class NormalModeGUI:
    def __init__(self):
        self.blocker = SimpleWebsiteBlocker()
        self.root = tk.Tk()
        self.root.title("Bloqueador de Sitios Web - Modo Normal")
        self.root.geometry("600x500")
        self.root.configure(bg='#f0f0f0')
        
        self.setup_ui()
        self.refresh_blocked_sites()
        
    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg='#3498db', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(
            header_frame,
            text="🔒 MODO NORMAL - Bloqueo Inmediato",
            font=('Arial', 16, 'bold'),
            bg='#3498db',
            fg='white'
        )
        header_label.pack(expand=True)
        
        # Botón volver
        back_button = tk.Button(
            header_frame,
            text="← Volver",
            font=('Arial', 10),
            bg='#2980b9',
            fg='white',
            relief='flat',
            cursor='hand2',
            command=self.go_back,
            highlightthickness=0,
            bd=0
        )
        back_button.place(x=10, y=15)
        
        # Main content
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Sección para agregar sitios
        add_frame = tk.LabelFrame(main_frame, text="🌐 Agregar Sitio Web", font=('Arial', 12, 'bold'), bg='#fff5f5', fg='#2c3e50')
        add_frame.pack(fill='x', pady=(0, 20))
        
        input_frame = tk.Frame(add_frame, bg='#fff5f5')
        input_frame.pack(fill='x', padx=15, pady=15)
        
        tk.Label(input_frame, text="🔗 URL:", font=('Arial', 10, 'bold'), bg='#fff5f5', fg='#34495e').pack(side='left')
        
        self.url_entry = tk.Entry(input_frame, font=('Arial', 10), width=40)
        self.url_entry.pack(side='left', padx=(10, 10), fill='x', expand=True)
        self.url_entry.bind('<Return>', lambda e: self.add_site())
        
        add_button = tk.Button(
            input_frame,
            text="Bloquear",
            font=('Arial', 10, 'bold'),
            bg='#e74c3c',
            fg='white',
            cursor='hand2',
            command=self.add_site,
            highlightthickness=0,
            bd=0
        )
        add_button.pack(side='right')
        
        # Lista de sitios bloqueados
        list_frame = tk.LabelFrame(main_frame, text="Sitios Bloqueados", font=('Arial', 12, 'bold'), bg='#f0f0f0')
        list_frame.pack(fill='both', expand=True)
        
        # Listbox con scrollbar
        listbox_frame = tk.Frame(list_frame, bg='#f0f0f0')
        listbox_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.sites_listbox = tk.Listbox(
            listbox_frame,
            font=('Arial', 10),
            yscrollcommand=scrollbar.set,
            selectmode='single'
        )
        self.sites_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.sites_listbox.yview)
        
        # Botones de acción
        buttons_frame = tk.Frame(list_frame, bg='#f0f0f0')
        buttons_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        remove_button = tk.Button(
            buttons_frame,
            text="Desbloquear Seleccionado",
            font=('Arial', 10),
            bg='#27ae60',
            fg='white',
            cursor='hand2',
            command=self.remove_selected_site,
            highlightthickness=0,
            bd=0
        )
        remove_button.pack(side='left', padx=(0, 10))
        
        clear_button = tk.Button(
            buttons_frame,
            text="Desbloquear Todos",
            font=('Arial', 10),
            bg='#f39c12',
            fg='white',
            cursor='hand2',
            command=self.clear_all_sites,
            highlightthickness=0,
            bd=0
        )
        clear_button.pack(side='left', padx=(0, 10))
        
        refresh_button = tk.Button(
            buttons_frame,
            text="Actualizar",
            font=('Arial', 10),
            bg='#3498db',
            fg='white',
            cursor='hand2',
            command=self.refresh_blocked_sites,
            highlightthickness=0,
            bd=0
        )
        refresh_button.pack(side='right')
        
    def add_site(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Advertencia", "Por favor ingresa una URL")
            return
            
        def block_site():
            try:
                self.blocker.add_site(url)
                self.root.after(0, lambda: [
                    messagebox.showinfo("Éxito", f"Sitio '{url}' bloqueado correctamente"),
                    self.url_entry.delete(0, tk.END),
                    self.refresh_blocked_sites()
                ])
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Error al bloquear el sitio: {str(e)}"))
                
        threading.Thread(target=block_site, daemon=True).start()
        
    def remove_selected_site(self):
        selection = self.sites_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Por favor selecciona un sitio para desbloquear")
            return
            
        site = self.sites_listbox.get(selection[0])
        
        def unblock_site():
            try:
                success, message = self.blocker.remove_site(site)
                if success:
                    self.root.after(0, lambda: [
                        messagebox.showinfo("Éxito", f"Sitio '{site}' desbloqueado correctamente"),
                        self.refresh_blocked_sites()
                    ])
                else:
                    self.root.after(0, lambda: messagebox.showerror("Error", message))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Error al desbloquear el sitio: {str(e)}"))
                
        threading.Thread(target=unblock_site, daemon=True).start()
        
    def clear_all_sites(self):
        if messagebox.askyesno("Confirmar", "¿Estás seguro de que quieres desbloquear todos los sitios?"):
            def clear_all():
                try:
                    self.blocker.clear_all_blocks()
                    self.root.after(0, lambda: [
                        messagebox.showinfo("Éxito", "Todos los sitios han sido desbloqueados"),
                        self.refresh_blocked_sites()
                    ])
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error al desbloquear los sitios: {str(e)}"))
                    
            threading.Thread(target=clear_all, daemon=True).start()
            
    def refresh_blocked_sites(self):
        self.sites_listbox.delete(0, tk.END)
        blocked_sites = self.blocker.get_normal_blocked_sites()
        for site in blocked_sites:
            self.sites_listbox.insert(tk.END, site)
            
    def stop_timer(self):
        """Detiene el temporizador"""
        if hasattr(self, 'timer_id'):
            self.root.after_cancel(self.timer_id)
            
    def go_back(self):
        self.stop_timer()
        self.root.destroy()
        selector = ModeSelector()
        selector.run()
        
    def run(self):
        self.root.mainloop()

class FriendModeGUI:
    def __init__(self):
        self.blocker = SimpleWebsiteBlocker()
        self.friend_manager = FriendModeManager()
        self.root = tk.Tk()
        self.root.title("Bloqueador de Sitios Web - Modo Amigo")
        self.root.geometry("700x600")
        self.root.configure(bg='#f0f0f0')
        
        self.setup_ui()
        self.load_friend_config()
        self.refresh_friend_sites()
        
    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg='#9b59b6', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(
            header_frame,
            text="🤝 MODO AMIGO - Control por Terceros",
            font=('Arial', 16, 'bold'),
            bg='#9b59b6',
            fg='white'
        )
        header_label.pack(expand=True)
        
        # Botón volver
        back_button = tk.Button(
            header_frame,
            text="← Volver",
            font=('Arial', 10),
            bg='#8e44ad',
            fg='white',
            relief='flat',
            cursor='hand2',
            command=self.go_back,
            highlightthickness=0,
            bd=0
        )
        back_button.place(x=10, y=15)
        
        # Main content con scroll
        canvas = tk.Canvas(self.root, bg='#f0f0f0')
        scrollbar = tk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f0f0f0')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        scrollbar.pack(side="right", fill="y", pady=20)
        
        main_frame = tk.Frame(scrollable_frame, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True)
        
        # Información sobre método disponible
        info_frame = tk.LabelFrame(main_frame, text="ℹ️ Información del Método", font=('Arial', 10, 'bold'), bg='#f0f8ff', fg='#2c3e50')
        info_frame.pack(fill='x', pady=(0, 15))
        
        info_text = tk.Text(info_frame, height=3, wrap=tk.WORD, bg='#f0f8ff', font=('Arial', 9), relief='flat', bd=0)
        info_text.pack(fill='x', padx=15, pady=10)
        info_text.insert('1.0', "📄 NOTA:\n\n" +
                        "Guarda la contraseña en un archivo de texto que puedes compartir con tu amigo por WhatsApp, Telegram, o cualquier método de mensajería que prefieras.")
        info_text.config(state='disabled')
        

        
        # Sección para agregar sitios
        add_frame = tk.LabelFrame(main_frame, text="Agregar Sitio Web", font=('Arial', 12, 'bold'), bg='#f0f0f0')
        add_frame.pack(fill='x', pady=(0, 20))
        
        input_frame = tk.Frame(add_frame, bg='#f0f0f0')
        input_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(input_frame, text="URL:", font=('Arial', 10), bg='#f0f0f0').pack(side='left')
        
        self.url_entry = tk.Entry(input_frame, font=('Arial', 10), width=40, relief='solid', bd=1)
        self.url_entry.pack(side='left', padx=(10, 10), fill='x', expand=True)
        self.url_entry.bind('<Return>', lambda e: self.add_friend_site())
        
        add_button = tk.Button(
            input_frame,
            text="🔒 Bloquear Sitio",
            font=('Arial', 10, 'bold'),
            bg='#e74c3c',
            fg='white',
            cursor='hand2',
            command=self.add_friend_site,
            relief='flat',
            padx=20,
            pady=8,
            highlightthickness=0,
            bd=0
        )
        add_button.pack(side='right', padx=(10, 0))
        
        # Lista de sitios bloqueados
        list_frame = tk.LabelFrame(main_frame, text="🚫 Sitios Bloqueados por Amigo", font=('Arial', 12, 'bold'), bg='#f8f9fa', fg='#2c3e50')
        list_frame.pack(fill='both', expand=True)
        
        # Listbox con scrollbar
        listbox_frame = tk.Frame(list_frame, bg='#f8f9fa')
        listbox_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.sites_listbox = tk.Listbox(
            listbox_frame,
            font=('Arial', 10),
            yscrollcommand=scrollbar.set,
            selectmode='single',
            relief='solid',
            bd=1,
            bg='white'
        )
        self.sites_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.sites_listbox.yview)
        
        # Botones de acción
        buttons_frame = tk.Frame(list_frame, bg='#f8f9fa')
        buttons_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        request_unblock_button = tk.Button(
            buttons_frame,
            text="🔓 Solicitar Desbloqueo",
            font=('Arial', 10, 'bold'),
            bg='#f39c12',
            fg='white',
            cursor='hand2',
            command=self.request_unblock,
            relief='flat',
            padx=15,
            pady=6,
            highlightthickness=0,
            bd=0
        )
        request_unblock_button.pack(side='left', padx=(0, 10))
        
        refresh_button = tk.Button(
            buttons_frame,
            text="Actualizar",
            font=('Arial', 10),
            bg='#3498db',
            fg='white',
            cursor='hand2',
            command=self.refresh_friend_sites,
            highlightthickness=0,
            bd=0
        )
        refresh_button.pack(side='right')
            
    def load_friend_config(self):
        """Cargar configuración del amigo"""
        # Método por defecto: nota
        pass
        
    def add_friend_site(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Advertencia", "Por favor ingresa una URL")
            return
            
        def block_site():
            try:
                # Generar contraseña
                password = self.friend_manager.generate_password()
                self.blocker.add_site(url, friend_mode=True, password=password)
                
                # Configurar método de nota temporal
                self.friend_manager.config['alternative_method'] = 'note'
                self.friend_manager.save_config()
                
                # Enviar contraseña usando nota temporal
                success, message = self.friend_manager.send_password_to_friend(password, url)
                
                if success:
                    final_message = f"🎉 ¡Sitio '{url}' bloqueado exitosamente!\n\n📝 Se ha guardado una nota local con la contraseña.\n\n💡 Tip: Comparte el archivo generado con tu amigo por WhatsApp, Telegram o tu método preferido."
                    
                    self.root.after(0, lambda: [
                        messagebox.showinfo("¡Éxito!", final_message),
                        self.url_entry.delete(0, tk.END),
                        self.refresh_friend_sites()
                    ])
                else:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Sitio bloqueado pero hubo un problema: {message}"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Error al bloquear el sitio: {str(e)}"))
                
        threading.Thread(target=block_site, daemon=True).start()
        
    def request_unblock(self):
        selection = self.sites_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Por favor selecciona un sitio")
            return
            
        site = self.sites_listbox.get(selection[0])
            
        # Solicitar contraseña al usuario
        dialog = tk.Toplevel(self.root)
        dialog.title("Contraseña de Desbloqueo")
        dialog.geometry("400x150")
        dialog.configure(bg='#f0f0f0')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Centrar el diálogo
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text=f"Ingresa la contraseña para desbloquear '{site}':", 
                font=('Arial', 10), bg='#f0f0f0').pack(pady=20)
        
        password_entry = tk.Entry(dialog, show='*', font=('Arial', 12), width=25)
        password_entry.pack(pady=10)
        password_entry.focus()
        
        def verify_and_unblock():
            password = password_entry.get()
            
            def unblock_site():
                try:
                    success, message = self.blocker.remove_site(site, password=password)
                    if success:
                        self.root.after(0, lambda: [
                            dialog.destroy(),
                            messagebox.showinfo("Éxito", f"Sitio '{site}' desbloqueado correctamente"),
                            self.refresh_friend_sites()
                        ])
                    else:
                        self.root.after(0, lambda: messagebox.showerror("Error", message))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error al desbloquear el sitio: {str(e)}"))
                    
            threading.Thread(target=unblock_site, daemon=True).start()
            
        verify_button = tk.Button(dialog, text="Desbloquear", command=verify_and_unblock,
                                 bg='#9b59b6', fg='white', font=('Arial', 10, 'bold'),
                                 highlightthickness=0, bd=0)
        verify_button.pack(pady=10)
        
        password_entry.bind('<Return>', lambda e: verify_and_unblock())
        
    def refresh_friend_sites(self):
        self.sites_listbox.delete(0, tk.END)
        friend_sites = self.blocker.get_friend_blocked_sites()
        for site in friend_sites:
            self.sites_listbox.insert(tk.END, site)
            
    def go_back(self):
        self.root.destroy()
        selector = ModeSelector()
        selector.run()
        
    def run(self):
        self.root.mainloop()

class StrictModeGUI:
    def __init__(self):
        self.blocker = SimpleWebsiteBlocker()
        self.root = tk.Tk()
        self.root.title("Bloqueador de Sitios Web - Modo Estricto")
        self.root.geometry("700x600")
        self.root.configure(bg='#f0f0f0')
        
        self.setup_ui()
        self.check_master_password()
        self.refresh_strict_sites()
        self.start_timer_update()
        
    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg='#e74c3c', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(
            header_frame,
            text="🔐 MODO ESTRICTO - Bloqueo con Temporizador",
            font=('Arial', 16, 'bold'),
            bg='#e74c3c',
            fg='white'
        )
        header_label.pack(expand=True)
        
        # Botón volver
        back_button = tk.Button(
            header_frame,
            text="← Volver",
            font=('Arial', 10),
            bg='#c0392b',
            fg='white',
            relief='flat',
            cursor='hand2',
            command=self.go_back,
            highlightthickness=0,
            bd=0
        )
        back_button.place(x=10, y=15)
        
        # Main content
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Sección para agregar sitios
        add_frame = tk.LabelFrame(main_frame, text="Agregar Sitio Web con Temporizador", font=('Arial', 12, 'bold'), bg='#f0f0f0')
        add_frame.pack(fill='x', pady=(0, 20))
        
        # URL input
        url_frame = tk.Frame(add_frame, bg='#f0f0f0')
        url_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(url_frame, text="URL:", font=('Arial', 10), bg='#f0f0f0').pack(side='left')
        
        self.url_entry = tk.Entry(url_frame, font=('Arial', 10), width=40)
        self.url_entry.pack(side='left', padx=(10, 10), fill='x', expand=True)
        
        # Time configuration
        time_frame = tk.Frame(add_frame, bg='#f0f0f0')
        time_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        tk.Label(time_frame, text="Duración del bloqueo:", font=('Arial', 10, 'bold'), bg='#f0f0f0').pack(anchor='w')
        
        time_inputs_frame = tk.Frame(time_frame, bg='#f0f0f0')
        time_inputs_frame.pack(fill='x', pady=5)
        
        # Días
        tk.Label(time_inputs_frame, text="Días:", font=('Arial', 9), bg='#f0f0f0').grid(row=0, column=0, padx=(0, 5))
        self.days_var = tk.StringVar(value="0")
        days_spinbox = tk.Spinbox(time_inputs_frame, from_=0, to=365, width=5, textvariable=self.days_var)
        days_spinbox.grid(row=0, column=1, padx=(0, 15))
        
        # Horas
        tk.Label(time_inputs_frame, text="Horas:", font=('Arial', 9), bg='#f0f0f0').grid(row=0, column=2, padx=(0, 5))
        self.hours_var = tk.StringVar(value="0")
        hours_spinbox = tk.Spinbox(time_inputs_frame, from_=0, to=23, width=5, textvariable=self.hours_var)
        hours_spinbox.grid(row=0, column=3, padx=(0, 15))
        
        # Minutos
        tk.Label(time_inputs_frame, text="Minutos:", font=('Arial', 9), bg='#f0f0f0').grid(row=0, column=4, padx=(0, 5))
        self.minutes_var = tk.StringVar(value="5")
        minutes_spinbox = tk.Spinbox(time_inputs_frame, from_=0, to=59, width=5, textvariable=self.minutes_var)
        minutes_spinbox.grid(row=0, column=5, padx=(0, 15))
        
        # Segundos
        tk.Label(time_inputs_frame, text="Segundos:", font=('Arial', 9), bg='#f0f0f0').grid(row=0, column=6, padx=(0, 5))
        self.seconds_var = tk.StringVar(value="0")
        seconds_spinbox = tk.Spinbox(time_inputs_frame, from_=0, to=59, width=5, textvariable=self.seconds_var)
        seconds_spinbox.grid(row=0, column=7)
        
        # Botón agregar
        add_button = tk.Button(
            add_frame,
            text="Bloquear con Temporizador",
            font=('Arial', 10, 'bold'),
            bg='#e74c3c',
            fg='white',
            cursor='hand2',
            command=self.add_strict_site,
            highlightthickness=0,
            bd=0
        )
        add_button.pack(pady=10)
        
        # Lista de sitios en modo estricto
        list_frame = tk.LabelFrame(main_frame, text="Sitios en Modo Estricto", font=('Arial', 12, 'bold'), bg='#f0f0f0')
        list_frame.pack(fill='both', expand=True)
        
        # Treeview para mostrar sitios con tiempo restante
        tree_frame = tk.Frame(list_frame, bg='#f0f0f0')
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('site', 'time_remaining')
        self.sites_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=8)
        
        self.sites_tree.heading('site', text='Sitio Web')
        self.sites_tree.heading('time_remaining', text='Tiempo Restante')
        
        self.sites_tree.column('site', width=300)
        self.sites_tree.column('time_remaining', width=200)
        
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.sites_tree.yview)
        self.sites_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        self.sites_tree.pack(side='left', fill='both', expand=True)
        tree_scrollbar.pack(side='right', fill='y')
        
        # Botones de acción
        buttons_frame = tk.Frame(list_frame, bg='#f0f0f0')
        buttons_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        unblock_button = tk.Button(
            buttons_frame,
            text="Desbloquear con Contraseña",
            font=('Arial', 10),
            bg='#f39c12',
            fg='white',
            cursor='hand2',
            command=self.unblock_strict_site,
            highlightthickness=0,
            bd=0
        )
        unblock_button.pack(side='left', padx=(0, 10))
        
        change_password_button = tk.Button(
            buttons_frame,
            text="Cambiar Contraseña",
            font=('Arial', 10),
            bg='#9b59b6',
            fg='white',
            cursor='hand2',
            command=self.change_master_password,
            highlightthickness=0,
            bd=0
        )
        change_password_button.pack(side='left', padx=(0, 10))
        
        refresh_button = tk.Button(
            buttons_frame,
            text="Actualizar",
            font=('Arial', 10),
            bg='#3498db',
            fg='white',
            cursor='hand2',
            command=self.refresh_strict_sites,
            highlightthickness=0,
            bd=0
        )
        refresh_button.pack(side='right')
        
    def check_master_password(self):
        if not self.blocker.has_master_password():
            self.set_master_password()
            
    def set_master_password(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Configurar Contraseña Maestra")
        dialog.geometry("400x200")
        dialog.configure(bg='#f0f0f0')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Centrar el diálogo
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text="Configura una contraseña maestra para el modo estricto:", 
                font=('Arial', 11), bg='#f0f0f0').pack(pady=20)
        
        password_entry = tk.Entry(dialog, show='*', font=('Arial', 12), width=30)
        password_entry.pack(pady=10)
        password_entry.focus()
        
        confirm_entry = tk.Entry(dialog, show='*', font=('Arial', 12), width=30)
        confirm_entry.pack(pady=10)
        
        tk.Label(dialog, text="Confirma la contraseña:", font=('Arial', 10), bg='#f0f0f0').pack()
        
        def save_password():
            password = password_entry.get()
            confirm = confirm_entry.get()
            
            if not password:
                messagebox.showerror("Error", "La contraseña no puede estar vacía")
                return
                
            if password != confirm:
                messagebox.showerror("Error", "Las contraseñas no coinciden")
                return
                
            self.blocker.set_master_password(password)
            messagebox.showinfo("Éxito", "Contraseña maestra configurada correctamente")
            dialog.destroy()
            
        save_button = tk.Button(dialog, text="Guardar", command=save_password, 
                               bg='#27ae60', fg='white', font=('Arial', 10, 'bold'),
                               highlightthickness=0, bd=0)
        save_button.pack(pady=20)
        
        password_entry.bind('<Return>', lambda e: confirm_entry.focus())
        confirm_entry.bind('<Return>', lambda e: save_password())
        
    def add_strict_site(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Advertencia", "Por favor ingresa una URL")
            return
            
        try:
            days = int(self.days_var.get())
            hours = int(self.hours_var.get())
            minutes = int(self.minutes_var.get())
            seconds = int(self.seconds_var.get())
        except ValueError:
            messagebox.showerror("Error", "Por favor ingresa valores numéricos válidos para el tiempo")
            return
            
        if days == 0 and hours == 0 and minutes == 0 and seconds == 0:
            messagebox.showwarning("Advertencia", "Por favor configura al menos 1 segundo de duración")
            return
            
        def block_site():
            try:
                self.blocker.add_site(url, strict_mode=True, days=days, hours=hours, minutes=minutes, seconds=seconds)
                self.root.after(0, lambda: [
                    messagebox.showinfo("Éxito", f"Sitio '{url}' bloqueado en modo estricto"),
                    self.url_entry.delete(0, tk.END),
                    self.refresh_strict_sites()
                ])
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Error al bloquear el sitio: {str(e)}"))
                
        threading.Thread(target=block_site, daemon=True).start()
        
    def unblock_strict_site(self):
        selection = self.sites_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Por favor selecciona un sitio para desbloquear")
            return
            
        item = self.sites_tree.item(selection[0])
        site = item['values'][0]
        
        # Diálogo para ingresar contraseña
        dialog = tk.Toplevel(self.root)
        dialog.title("Verificar Contraseña")
        dialog.geometry("350x150")
        dialog.configure(bg='#f0f0f0')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Centrar el diálogo
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text=f"Ingresa la contraseña para desbloquear '{site}':", 
                font=('Arial', 10), bg='#f0f0f0').pack(pady=20)
        
        password_entry = tk.Entry(dialog, show='*', font=('Arial', 12), width=25)
        password_entry.pack(pady=10)
        password_entry.focus()
        
        def verify_and_unblock():
            password = password_entry.get()
            
            def unblock_site():
                try:
                    # Usar el método remove_site que ahora maneja el nuevo sistema
                    success, message = self.blocker.remove_site(site, password=password)
                    if success:
                        self.root.after(0, lambda: [
                            dialog.destroy(),
                            messagebox.showinfo("Éxito", f"Sitio '{site}' desbloqueado correctamente"),
                            self.refresh_strict_sites()
                        ])
                    else:
                        self.root.after(0, lambda: messagebox.showerror("Error", message))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error al desbloquear el sitio: {str(e)}"))
                    
            threading.Thread(target=unblock_site, daemon=True).start()
            
        verify_button = tk.Button(dialog, text="Desbloquear", command=verify_and_unblock,
                                 bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'),
                                 highlightthickness=0, bd=0)
        verify_button.pack(pady=10)
        
        password_entry.bind('<Return>', lambda e: verify_and_unblock())
        
    def change_master_password(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Cambiar Contraseña Maestra")
        dialog.geometry("400x250")
        dialog.configure(bg='#f0f0f0')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Centrar el diálogo
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text="Contraseña actual:", font=('Arial', 10), bg='#f0f0f0').pack(pady=(20, 5))
        current_entry = tk.Entry(dialog, show='*', font=('Arial', 12), width=30)
        current_entry.pack(pady=5)
        current_entry.focus()
        
        tk.Label(dialog, text="Nueva contraseña:", font=('Arial', 10), bg='#f0f0f0').pack(pady=(10, 5))
        new_entry = tk.Entry(dialog, show='*', font=('Arial', 12), width=30)
        new_entry.pack(pady=5)
        
        tk.Label(dialog, text="Confirmar nueva contraseña:", font=('Arial', 10), bg='#f0f0f0').pack(pady=(10, 5))
        confirm_entry = tk.Entry(dialog, show='*', font=('Arial', 12), width=30)
        confirm_entry.pack(pady=5)
        
        def change_password():
            current = current_entry.get()
            new_password = new_entry.get()
            confirm = confirm_entry.get()
            
            if not self.blocker.verify_master_password(current):
                messagebox.showerror("Error", "Contraseña actual incorrecta")
                return
                
            if not new_password:
                messagebox.showerror("Error", "La nueva contraseña no puede estar vacía")
                return
                
            if new_password != confirm:
                messagebox.showerror("Error", "Las contraseñas no coinciden")
                return
                
            self.blocker.set_master_password(new_password)
            messagebox.showinfo("Éxito", "Contraseña cambiada correctamente")
            dialog.destroy()
            
        change_button = tk.Button(dialog, text="Cambiar Contraseña", command=change_password,
                                 bg='#9b59b6', fg='white', font=('Arial', 10, 'bold'),
                                 highlightthickness=0, bd=0)
        change_button.pack(pady=20)
        
    def refresh_strict_sites(self):
        # Limpiar el treeview
        for item in self.sites_tree.get_children():
            self.sites_tree.delete(item)
            
        # Obtener sitios en modo estricto desde el nuevo sistema
        strict_sites = self.blocker.get_strict_sites_info()
        
        for site_info in strict_sites:
            domain = site_info['domain']
            time_str = site_info['remaining_formatted']
            
            self.sites_tree.insert('', 'end', values=(domain, time_str))
                
    def start_timer_update(self):
        """Inicia la actualización automática del temporizador"""
        self.update_timer()
        
    def update_timer(self):
        """Actualiza el temporizador y programa la siguiente actualización"""
        self.refresh_strict_sites()
        self.timer_id = self.root.after(1000, self.update_timer)  # Actualizar cada segundo
        
    def stop_timer(self):
        """Detiene el temporizador"""
        if hasattr(self, 'timer_id'):
            self.root.after_cancel(self.timer_id)
            
    def go_back(self):
        self.stop_timer()
        self.root.destroy()
        selector = ModeSelector()
        selector.run()
        
    def run(self):
        # Inicializar la lista de sitios y el temporizador
        self.refresh_strict_sites()
        self.start_timer_update()
        self.root.mainloop()

def main():
    selector = ModeSelector()
    selector.run()

if __name__ == "__main__":
    main()