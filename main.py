import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
from website_blocker import SimpleWebsiteBlocker
import ctypes
import sys
import os

class SimpleBlockerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Bloqueador Simple de Sitios Web")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # Inicializar bloqueador
        self.blocker = SimpleWebsiteBlocker()
        
        # Verificar permisos de administrador
        self.is_admin = self.check_admin_rights()
        
        self.setup_ui()
        self.refresh_blocked_sites()
        
        # Configurar cierre de ventana
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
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
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Título
        title_label = ttk.Label(main_frame, text="🚫 Bloqueador Simple de Sitios Web", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Estado de permisos
        if self.is_admin:
            status_text = "✅ Ejecutándose con permisos de administrador"
            status_color = "green"
        else:
            status_text = "⚠️ Sin permisos de administrador - Funcionalidad limitada"
            status_color = "red"
        
        status_label = ttk.Label(main_frame, text=status_text, foreground=status_color)
        status_label.grid(row=1, column=0, columnspan=3, pady=(0, 20))
        
        # Sección para agregar sitios
        add_frame = ttk.LabelFrame(main_frame, text="Agregar Sitio Web", padding="10")
        add_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        add_frame.columnconfigure(1, weight=1)
        
        ttk.Label(add_frame, text="URL:").grid(row=0, column=0, padx=(0, 10), sticky=tk.W)
        
        self.url_entry = ttk.Entry(add_frame, font=('Arial', 10))
        self.url_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        self.url_entry.bind('<Return>', lambda e: self.add_site())
        
        self.add_button = ttk.Button(add_frame, text="🚫 Bloquear", command=self.add_site)
        self.add_button.grid(row=0, column=2)
        
        # Instrucciones
        instructions = ttk.Label(add_frame, 
                               text="Ejemplos: youtube.com, facebook.com, instagram.com",
                               font=('Arial', 9), foreground="gray")
        instructions.grid(row=1, column=0, columnspan=3, pady=(5, 0), sticky=tk.W)
        
        # Lista de sitios bloqueados
        list_frame = ttk.LabelFrame(main_frame, text="Sitios Bloqueados", padding="10")
        list_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 20))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Treeview para mostrar sitios
        self.sites_tree = ttk.Treeview(list_frame, columns=('Site',), show='headings', height=10)
        self.sites_tree.heading('Site', text='Sitio Web Bloqueado')
        self.sites_tree.column('Site', width=400)
        
        # Scrollbar para la lista
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.sites_tree.yview)
        self.sites_tree.configure(yscrollcommand=scrollbar.set)
        
        self.sites_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Botones de acción
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=4, column=0, columnspan=3, pady=(0, 10))
        
        self.remove_button = ttk.Button(buttons_frame, text="🔓 Desbloquear Seleccionado", 
                                       command=self.remove_selected_site)
        self.remove_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_button = ttk.Button(buttons_frame, text="🔓 Desbloquear Todos", 
                                      command=self.clear_all_sites)
        self.clear_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.refresh_button = ttk.Button(buttons_frame, text="🔄 Actualizar", 
                                        command=self.refresh_blocked_sites)
        self.refresh_button.pack(side=tk.LEFT)
        
        # Información adicional
        info_frame = ttk.Frame(main_frame)
        info_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        info_text = ("💡 Los sitios se bloquean inmediatamente al agregarlos.\n"
                    "💡 Reinicia tu navegador después de bloquear/desbloquear sitios.\n"
                    "💡 Para funcionar correctamente, ejecuta como administrador.")
        
        info_label = ttk.Label(info_frame, text=info_text, font=('Arial', 9), 
                              foreground="blue", justify=tk.LEFT)
        info_label.pack(anchor=tk.W)
        
        # Configurar peso de filas para redimensionamiento
        main_frame.rowconfigure(3, weight=1)
    
    def add_site(self):
        """Agrega un sitio a la lista de bloqueados"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("Advertencia", "Por favor ingresa una URL")
            return
        
        if not self.is_admin:
            messagebox.showerror("Error de Permisos", 
                               "Se requieren permisos de administrador para bloquear sitios.\n\n"
                               "Cierra la aplicación y ejecútala como administrador.")
            return
        
        # Ejecutar en hilo separado para no bloquear la UI
        def block_site():
            try:
                success = self.blocker.add_site(url)
                
                # Actualizar UI en el hilo principal
                self.root.after(0, lambda: self.on_site_blocked(success, url))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Error bloqueando sitio: {e}"))
        
        # Deshabilitar botón mientras se procesa
        self.add_button.config(state='disabled', text="Bloqueando...")
        
        thread = threading.Thread(target=block_site, daemon=True)
        thread.start()
    
    def on_site_blocked(self, success, url):
        """Callback cuando se completa el bloqueo"""
        # Rehabilitar botón
        self.add_button.config(state='normal', text="🚫 Bloquear")
        
        if success:
            messagebox.showinfo("Éxito", f"Sitio '{url}' bloqueado correctamente")
            self.url_entry.delete(0, tk.END)
            self.refresh_blocked_sites()
        else:
            messagebox.showerror("Error", f"No se pudo bloquear el sitio '{url}'")
    
    def remove_selected_site(self):
        """Remueve el sitio seleccionado de la lista"""
        selection = self.sites_tree.selection()
        
        if not selection:
            messagebox.showwarning("Advertencia", "Por favor selecciona un sitio para desbloquear")
            return
        
        if not self.is_admin:
            messagebox.showerror("Error de Permisos", 
                               "Se requieren permisos de administrador para desbloquear sitios.")
            return
        
        item = self.sites_tree.item(selection[0])
        site = item['values'][0]
        
        # Confirmar acción
        if messagebox.askyesno("Confirmar", f"¿Desbloquear '{site}'?"):
            def unblock_site():
                try:
                    success = self.blocker.remove_site(site)
                    self.root.after(0, lambda: self.on_site_unblocked(success, site))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error desbloqueando sitio: {e}"))
            
            thread = threading.Thread(target=unblock_site, daemon=True)
            thread.start()
    
    def on_site_unblocked(self, success, site):
        """Callback cuando se completa el desbloqueo"""
        if success:
            messagebox.showinfo("Éxito", f"Sitio '{site}' desbloqueado correctamente")
            self.refresh_blocked_sites()
        else:
            messagebox.showerror("Error", f"No se pudo desbloquear el sitio '{site}'")
    
    def clear_all_sites(self):
        """Desbloquea todos los sitios"""
        if not self.is_admin:
            messagebox.showerror("Error de Permisos", 
                               "Se requieren permisos de administrador para desbloquear sitios.")
            return
        
        blocked_sites = self.blocker.get_blocked_sites()
        
        if not blocked_sites:
            messagebox.showinfo("Información", "No hay sitios bloqueados")
            return
        
        # Confirmar acción
        if messagebox.askyesno("Confirmar", 
                              f"¿Desbloquear todos los {len(blocked_sites)} sitios?"):
            def clear_all():
                try:
                    success = self.blocker.clear_all_blocks()
                    self.root.after(0, lambda: self.on_all_sites_cleared(success))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error desbloqueando sitios: {e}"))
            
            thread = threading.Thread(target=clear_all, daemon=True)
            thread.start()
    
    def on_all_sites_cleared(self, success):
        """Callback cuando se completa el desbloqueo masivo"""
        if success:
            messagebox.showinfo("Éxito", "Todos los sitios han sido desbloqueados")
            self.refresh_blocked_sites()
        else:
            messagebox.showerror("Error", "No se pudieron desbloquear todos los sitios")
    
    def refresh_blocked_sites(self):
        """Actualiza la lista de sitios bloqueados"""
        # Limpiar lista actual
        for item in self.sites_tree.get_children():
            self.sites_tree.delete(item)
        
        # Obtener sitios bloqueados
        blocked_sites = self.blocker.get_blocked_sites()
        
        # Agregar sitios a la lista
        for site in blocked_sites:
            self.sites_tree.insert('', tk.END, values=(site,))
        
        # Actualizar título del frame
        count = len(blocked_sites)
        list_frame = self.sites_tree.master
        list_frame.config(text=f"Sitios Bloqueados ({count})")
    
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
        app = SimpleBlockerGUI()
        app.run()
    except Exception as e:
        messagebox.showerror("Error Fatal", f"Error iniciando la aplicación: {e}")

if __name__ == "__main__":
    main()