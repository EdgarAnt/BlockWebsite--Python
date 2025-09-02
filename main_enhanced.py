import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
from website_blocker import SimpleWebsiteBlocker
import ctypes
import sys
import os
from datetime import datetime

class EnhancedBlockerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Bloqueador de Sitios Web - Modo Normal y Estricto")
        self.root.geometry("700x650")
        self.root.resizable(True, True)
        
        # Inicializar bloqueador
        self.blocker = SimpleWebsiteBlocker()
        
        # Variables de la interfaz
        self.blocking_mode = tk.StringVar(value="normal")
        self.days_var = tk.IntVar()
        self.hours_var = tk.IntVar()
        self.minutes_var = tk.IntVar()
        self.seconds_var = tk.IntVar()
        
        # Verificar permisos de administrador
        self.is_admin = self.check_admin_rights()
        
        self.setup_ui()
        self.refresh_blocked_sites()
        self.update_strict_sites_display()
        
        # Configurar cierre de ventana
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Actualizar información cada 30 segundos
        self.update_timer()
    
    def check_admin_rights(self):
        """Verifica si se ejecuta con permisos de administrador"""
        try:
            if os.name == 'nt':  # Windows
                return ctypes.windll.shell32.IsUserAnAdmin()
            else:
                return os.geteuid() == 0
        except:
            return False
    
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        # Frame principal con scroll
        canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        main_frame = ttk.Frame(scrollable_frame, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # Título
        title_label = ttk.Label(main_frame, text="🚫 Bloqueador de Sitios Web Avanzado", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 10))
        
        # Estado de permisos
        if self.is_admin:
            status_text = "✅ Ejecutándose con permisos de administrador"
            status_color = "green"
        else:
            status_text = "⚠️ Sin permisos de administrador - Funcionalidad limitada"
            status_color = "red"
        
        status_label = ttk.Label(main_frame, text=status_text, foreground=status_color)
        status_label.pack(pady=(0, 15))
        
        # Configuración de contraseña maestra
        self.setup_password_section(main_frame)
        
        # Sección de modo de bloqueo
        self.setup_mode_section(main_frame)
        
        # Sección para agregar sitios
        self.setup_add_site_section(main_frame)
        
        # Lista de sitios bloqueados normalmente
        self.setup_normal_sites_section(main_frame)
        
        # Lista de sitios en modo estricto
        self.setup_strict_sites_section(main_frame)
        
        # Botones de acción
        self.setup_action_buttons(main_frame)
        
        # Información adicional
        self.setup_info_section(main_frame)
    
    def setup_password_section(self, parent):
        """Configura la sección de contraseña maestra"""
        password_frame = ttk.LabelFrame(parent, text="Configuración de Contraseña Maestra", padding="10")
        password_frame.pack(fill="x", pady=(0, 15))
        
        if self.blocker.has_master_password():
            ttk.Label(password_frame, text="✅ Contraseña maestra configurada", 
                     foreground="green").pack(anchor="w")
            ttk.Button(password_frame, text="Cambiar Contraseña", 
                      command=self.change_master_password).pack(anchor="w", pady=(5, 0))
        else:
            ttk.Label(password_frame, text="⚠️ No hay contraseña maestra configurada", 
                     foreground="orange").pack(anchor="w")
            ttk.Button(password_frame, text="Configurar Contraseña", 
                      command=self.set_master_password).pack(anchor="w", pady=(5, 0))
    
    def setup_mode_section(self, parent):
        """Configura la sección de selección de modo"""
        mode_frame = ttk.LabelFrame(parent, text="Modo de Bloqueo", padding="10")
        mode_frame.pack(fill="x", pady=(0, 15))
        
        # Radio buttons para modo
        ttk.Radiobutton(mode_frame, text="🔒 Modo Normal (bloqueo inmediato)", 
                       variable=self.blocking_mode, value="normal",
                       command=self.on_mode_change).pack(anchor="w")
        
        ttk.Radiobutton(mode_frame, text="🔐 Modo Estricto (con temporizador y contraseña)", 
                       variable=self.blocking_mode, value="strict",
                       command=self.on_mode_change).pack(anchor="w", pady=(5, 0))
        
        # Frame para configuración de tiempo (inicialmente oculto)
        self.time_config_frame = ttk.Frame(mode_frame)
        
        ttk.Label(self.time_config_frame, text="Duración del bloqueo:").pack(anchor="w", pady=(10, 5))
        
        time_inputs_frame = ttk.Frame(self.time_config_frame)
        time_inputs_frame.pack(anchor="w")
        
        # Inputs para tiempo
        ttk.Label(time_inputs_frame, text="Días:").grid(row=0, column=0, padx=(0, 5))
        ttk.Spinbox(time_inputs_frame, from_=0, to=365, width=5, textvariable=self.days_var).grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(time_inputs_frame, text="Horas:").grid(row=0, column=2, padx=(0, 5))
        ttk.Spinbox(time_inputs_frame, from_=0, to=23, width=5, textvariable=self.hours_var).grid(row=0, column=3, padx=(0, 10))
        
        ttk.Label(time_inputs_frame, text="Minutos:").grid(row=0, column=4, padx=(0, 5))
        ttk.Spinbox(time_inputs_frame, from_=0, to=59, width=5, textvariable=self.minutes_var).grid(row=0, column=5, padx=(0, 10))
        
        ttk.Label(time_inputs_frame, text="Segundos:").grid(row=0, column=6, padx=(0, 5))
        ttk.Spinbox(time_inputs_frame, from_=0, to=59, width=5, textvariable=self.seconds_var).grid(row=0, column=7)
    
    def setup_add_site_section(self, parent):
        """Configura la sección para agregar sitios"""
        add_frame = ttk.LabelFrame(parent, text="Agregar Sitio Web", padding="10")
        add_frame.pack(fill="x", pady=(0, 15))
        
        url_frame = ttk.Frame(add_frame)
        url_frame.pack(fill="x")
        
        ttk.Label(url_frame, text="URL:").pack(side="left", padx=(0, 10))
        
        self.url_entry = ttk.Entry(url_frame, font=('Arial', 10))
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.url_entry.bind('<Return>', lambda e: self.add_site())
        
        self.add_button = ttk.Button(url_frame, text="🚫 Bloquear", command=self.add_site)
        self.add_button.pack(side="left")
        
        # Instrucciones
        instructions = ttk.Label(add_frame, 
                               text="Ejemplos: youtube.com, facebook.com, instagram.com",
                               font=('Arial', 9), foreground="gray")
        instructions.pack(anchor="w", pady=(5, 0))
    
    def setup_normal_sites_section(self, parent):
        """Configura la sección de sitios bloqueados normalmente"""
        self.normal_sites_frame = ttk.LabelFrame(parent, text="Sitios Bloqueados (Modo Normal)", padding="10")
        self.normal_sites_frame.pack(fill="x", pady=(0, 15))
        
        # Treeview para sitios normales
        self.normal_sites_tree = ttk.Treeview(self.normal_sites_frame, columns=('Site',), show='headings', height=6)
        self.normal_sites_tree.heading('Site', text='Sitio Web')
        self.normal_sites_tree.column('Site', width=400)
        
        # Scrollbar
        normal_scrollbar = ttk.Scrollbar(self.normal_sites_frame, orient=tk.VERTICAL, command=self.normal_sites_tree.yview)
        self.normal_sites_tree.configure(yscrollcommand=normal_scrollbar.set)
        
        self.normal_sites_tree.pack(side="left", fill="both", expand=True)
        normal_scrollbar.pack(side="right", fill="y")
    
    def setup_strict_sites_section(self, parent):
        """Configura la sección de sitios en modo estricto"""
        self.strict_sites_frame = ttk.LabelFrame(parent, text="Sitios en Modo Estricto", padding="10")
        self.strict_sites_frame.pack(fill="x", pady=(0, 15))
        
        # Treeview para sitios estrictos
        self.strict_sites_tree = ttk.Treeview(self.strict_sites_frame, 
                                            columns=('Site', 'Remaining'), show='headings', height=6)
        self.strict_sites_tree.heading('Site', text='Sitio Web')
        self.strict_sites_tree.heading('Remaining', text='Tiempo Restante')
        self.strict_sites_tree.column('Site', width=300)
        self.strict_sites_tree.column('Remaining', width=200)
        
        # Scrollbar
        strict_scrollbar = ttk.Scrollbar(self.strict_sites_frame, orient=tk.VERTICAL, command=self.strict_sites_tree.yview)
        self.strict_sites_tree.configure(yscrollcommand=strict_scrollbar.set)
        
        self.strict_sites_tree.pack(side="left", fill="both", expand=True)
        strict_scrollbar.pack(side="right", fill="y")
    
    def setup_action_buttons(self, parent):
        """Configura los botones de acción"""
        buttons_frame = ttk.Frame(parent)
        buttons_frame.pack(pady=(0, 15))
        
        ttk.Button(buttons_frame, text="🔓 Desbloquear Seleccionado (Normal)", 
                  command=self.remove_normal_site).pack(side="left", padx=(0, 10))
        
        ttk.Button(buttons_frame, text="🔐 Desbloquear Seleccionado (Estricto)", 
                  command=self.remove_strict_site).pack(side="left", padx=(0, 10))
        
        ttk.Button(buttons_frame, text="🔄 Actualizar", 
                  command=self.refresh_all).pack(side="left")
    
    def setup_info_section(self, parent):
        """Configura la sección de información"""
        info_frame = ttk.Frame(parent)
        info_frame.pack(fill="x")
        
        info_text = ("💡 Modo Normal: Bloqueo inmediato, desbloqueo simple\n"
                    "💡 Modo Estricto: Bloqueo con temporizador, requiere contraseña para desbloquear\n"
                    "💡 Reinicia tu navegador después de bloquear/desbloquear sitios\n"
                    "💡 Para funcionar correctamente, ejecuta como administrador")
        
        info_label = ttk.Label(info_frame, text=info_text, font=('Arial', 9), 
                              foreground="blue", justify=tk.LEFT)
        info_label.pack(anchor="w")
    
    def on_mode_change(self):
        """Maneja el cambio de modo"""
        if self.blocking_mode.get() == "strict":
            if not self.blocker.has_master_password():
                messagebox.showwarning("Contraseña Requerida", 
                                     "Debes configurar una contraseña maestra antes de usar el modo estricto.")
                self.blocking_mode.set("normal")
                return
            self.time_config_frame.pack(fill="x", pady=(5, 0))
        else:
            self.time_config_frame.pack_forget()
    
    def set_master_password(self):
        """Configura la contraseña maestra"""
        password = simpledialog.askstring("Contraseña Maestra", 
                                        "Ingresa una contraseña maestra para el modo estricto:", 
                                        show='*')
        if password:
            if len(password) < 4:
                messagebox.showerror("Error", "La contraseña debe tener al menos 4 caracteres")
                return
            
            confirm = simpledialog.askstring("Confirmar Contraseña", 
                                           "Confirma la contraseña:", show='*')
            if password == confirm:
                if self.blocker.set_master_password(password):
                    messagebox.showinfo("Éxito", "Contraseña maestra configurada correctamente")
                    self.setup_password_section(self.root.winfo_children()[0].winfo_children()[0].winfo_children()[0])
                else:
                    messagebox.showerror("Error", "No se pudo configurar la contraseña")
            else:
                messagebox.showerror("Error", "Las contraseñas no coinciden")
    
    def change_master_password(self):
        """Cambia la contraseña maestra"""
        old_password = simpledialog.askstring("Contraseña Actual", 
                                            "Ingresa la contraseña actual:", show='*')
        if old_password and self.blocker.verify_master_password(old_password):
            self.set_master_password()
        else:
            messagebox.showerror("Error", "Contraseña incorrecta")
    
    def add_site(self):
        """Agrega un sitio según el modo seleccionado"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("Advertencia", "Por favor ingresa una URL")
            return
        
        if not self.is_admin:
            messagebox.showerror("Error de Permisos", 
                               "Se requieren permisos de administrador para bloquear sitios.")
            return
        
        mode = self.blocking_mode.get()
        
        if mode == "strict":
            days = self.days_var.get()
            hours = self.hours_var.get()
            minutes = self.minutes_var.get()
            seconds = self.seconds_var.get()
            
            if days == 0 and hours == 0 and minutes == 0 and seconds == 0:
                messagebox.showwarning("Advertencia", "Debes especificar al menos un tiempo de bloqueo")
                return
            
            def block_strict_site():
                try:
                    success = self.blocker.add_site(url, strict_mode=True, 
                                                   days=days, hours=hours, 
                                                   minutes=minutes, seconds=seconds)
                    self.root.after(0, lambda: self.on_site_blocked(success, url, "estricto"))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error: {e}"))
            
            thread = threading.Thread(target=block_strict_site, daemon=True)
            thread.start()
        else:
            def block_normal_site():
                try:
                    success = self.blocker.add_site(url)
                    self.root.after(0, lambda: self.on_site_blocked(success, url, "normal"))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error: {e}"))
            
            thread = threading.Thread(target=block_normal_site, daemon=True)
            thread.start()
        
        self.add_button.config(state='disabled', text="Bloqueando...")
    
    def on_site_blocked(self, success, url, mode):
        """Callback cuando se completa el bloqueo"""
        self.add_button.config(state='normal', text="🚫 Bloquear")
        
        if success:
            messagebox.showinfo("Éxito", f"Sitio '{url}' bloqueado en modo {mode}")
            self.url_entry.delete(0, tk.END)
            self.refresh_all()
        else:
            messagebox.showerror("Error", f"No se pudo bloquear el sitio '{url}'")
    
    def remove_normal_site(self):
        """Remueve un sitio del modo normal"""
        selection = self.normal_sites_tree.selection()
        
        if not selection:
            messagebox.showwarning("Advertencia", "Selecciona un sitio para desbloquear")
            return
        
        item = self.normal_sites_tree.item(selection[0])
        site = item['values'][0]
        
        # Verificar si está en modo estricto
        if self.blocker.is_in_strict_mode(site):
            messagebox.showwarning("Modo Estricto", 
                                 "Este sitio está en modo estricto. Usa el botón correspondiente.")
            return
        
        if messagebox.askyesno("Confirmar", f"¿Desbloquear '{site}'?"):
            def unblock_site():
                try:
                    success, message = self.blocker.remove_site(site)
                    self.root.after(0, lambda: self.on_site_unblocked(success, site, message))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error: {e}"))
            
            thread = threading.Thread(target=unblock_site, daemon=True)
            thread.start()
    
    def remove_strict_site(self):
        """Remueve un sitio del modo estricto"""
        selection = self.strict_sites_tree.selection()
        
        if not selection:
            messagebox.showwarning("Advertencia", "Selecciona un sitio para desbloquear")
            return
        
        item = self.strict_sites_tree.item(selection[0])
        site = item['values'][0]
        
        password = simpledialog.askstring("Contraseña", 
                                        "Ingresa la contraseña para desbloquear:", show='*')
        
        if password:
            def unblock_strict_site():
                try:
                    success, message = self.blocker.remove_site(site, password)
                    self.root.after(0, lambda: self.on_site_unblocked(success, site, message))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error: {e}"))
            
            thread = threading.Thread(target=unblock_strict_site, daemon=True)
            thread.start()
    
    def on_site_unblocked(self, success, site, message):
        """Callback cuando se completa el desbloqueo"""
        if success:
            messagebox.showinfo("Éxito", message)
        else:
            messagebox.showerror("Error", message)
        self.refresh_all()
    
    def refresh_blocked_sites(self):
        """Actualiza la lista de sitios bloqueados normalmente"""
        # Limpiar lista
        for item in self.normal_sites_tree.get_children():
            self.normal_sites_tree.delete(item)
        
        # Obtener sitios bloqueados
        blocked_sites = self.blocker.get_blocked_sites()
        strict_sites_info = self.blocker.get_strict_sites_info()
        
        # Filtrar sitios que no están en modo estricto
        normal_sites = [site for site in blocked_sites if site not in strict_sites_info]
        
        # Agregar sitios a la lista
        for site in normal_sites:
            self.normal_sites_tree.insert('', tk.END, values=(site,))
        
        # Actualizar título
        count = len(normal_sites)
        self.normal_sites_frame.config(text=f"Sitios Bloqueados (Modo Normal) - {count}")
    
    def update_strict_sites_display(self):
        """Actualiza la lista de sitios en modo estricto"""
        # Limpiar lista
        for item in self.strict_sites_tree.get_children():
            self.strict_sites_tree.delete(item)
        
        # Obtener sitios en modo estricto
        strict_sites_info = self.blocker.get_strict_sites_info()
        
        # Agregar sitios a la lista
        for site, info in strict_sites_info.items():
            remaining_hours = info['remaining_hours']
            remaining_minutes = info['remaining_minutes']
            remaining_seconds = info['remaining_seconds']
            
            if remaining_hours > 0:
                time_str = f"{remaining_hours}h {remaining_minutes}m {remaining_seconds}s"
            elif remaining_minutes > 0:
                time_str = f"{remaining_minutes}m {remaining_seconds}s"
            else:
                time_str = f"{remaining_seconds}s"
            
            self.strict_sites_tree.insert('', tk.END, values=(site, time_str))
        
        # Actualizar título
        count = len(strict_sites_info)
        self.strict_sites_frame.config(text=f"Sitios en Modo Estricto - {count}")
    
    def refresh_all(self):
        """Actualiza todas las listas"""
        self.refresh_blocked_sites()
        self.update_strict_sites_display()
    
    def update_timer(self):
        """Actualiza la información cada 30 segundos"""
        self.update_strict_sites_display()
        self.root.after(30000, self.update_timer)  # 30 segundos
    
    def on_closing(self):
        """Maneja el cierre de la aplicación"""
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Inicia la aplicación"""
        self.root.mainloop()

def main():
    """Función principal"""
    try:
        app = EnhancedBlockerGUI()
        app.run()
    except Exception as e:
        messagebox.showerror("Error Fatal", f"Error iniciando la aplicación: {e}")

if __name__ == "__main__":
    main()