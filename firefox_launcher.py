import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import threading
import json
from pathlib import Path
import sys

class MultiExecutableLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Dynamic Multi-Executable Launcher")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Configuration file path
        self.config_file = Path("multi_launcher_config.json")
        
        # Executable paths storage
        self.executable_paths = []
        
        # Load saved configuration
        self.load_config()
        
        # Create GUI
        self.create_widgets()
        
        # Apply modern styling
        self.apply_styling()
        
        # Setup window icon and properties for taskbar pinning
        self.setup_window_properties()
        
    def setup_window_properties(self):
        """Setup window properties for better taskbar integration"""
        try:
            # Set window icon if available
            if hasattr(sys, '_MEIPASS'):
                # Running as compiled executable
                icon_path = os.path.join(sys._MEIPASS, 'icon.ico')
                if os.path.exists(icon_path):
                    self.root.iconbitmap(icon_path)
            
            # Set window class for better taskbar recognition
            self.root.wm_class("MultiExecutableLauncher", "Multi-Executable Launcher")
        except Exception as e:
            print(f"Icon setup warning: {e}")
    
    def create_widgets(self):
        # Main frame with scrollable content
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Dynamic Multi-Executable Launcher", 
                               font=("Segoe UI", 16, "bold"))
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Executable management section
        exec_frame = ttk.LabelFrame(main_frame, text="Executable Management", padding="15")
        exec_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        exec_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Add executable buttons
        button_frame = ttk.Frame(exec_frame)
        button_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(button_frame, text="Add Executable", 
                  command=self.add_executable).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Add Multiple", 
                  command=self.add_multiple_executables).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Remove Selected", 
                  command=self.remove_selected).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Clear All", 
                  command=self.clear_all).pack(side=tk.LEFT)
        
        # Executable list with scrollbar
        list_frame = ttk.Frame(exec_frame)
        list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        exec_frame.rowconfigure(1, weight=1)
        
        # Treeview for better display
        self.exe_tree = ttk.Treeview(list_frame, columns=("path", "size", "status"), show="headings", height=8)
        self.exe_tree.heading("path", text="Executable Path")
        self.exe_tree.heading("size", text="Size")
        self.exe_tree.heading("status", text="Status")
        
        # Configure column widths
        self.exe_tree.column("path", width=400)
        self.exe_tree.column("size", width=80)
        self.exe_tree.column("status", width=100)
        
        # Scrollbars for treeview
        tree_scrollbar_v = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.exe_tree.yview)
        tree_scrollbar_h = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.exe_tree.xview)
        self.exe_tree.configure(yscrollcommand=tree_scrollbar_v.set, xscrollcommand=tree_scrollbar_h.set)
        
        self.exe_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_scrollbar_v.grid(row=0, column=1, sticky=(tk.N, tk.S))
        tree_scrollbar_h.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        list_frame.rowconfigure(0, weight=1)
        list_frame.columnconfigure(0, weight=1)
        
        # Launch options frame
        launch_frame = ttk.LabelFrame(main_frame, text="Launch Options", padding="15")
        launch_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Launch delay option
        delay_frame = ttk.Frame(launch_frame)
        delay_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(delay_frame, text="Launch Delay (seconds):").pack(side=tk.LEFT)
        self.delay_var = tk.StringVar(value="0.5")
        delay_spin = ttk.Spinbox(delay_frame, from_=0, to=10, increment=0.1, 
                                width=10, textvariable=self.delay_var)
        delay_spin.pack(side=tk.LEFT, padx=(10, 0))
        
        # Separate profiles option
        self.separate_profiles_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(delay_frame, text="Use separate profiles (for browsers)", 
                       variable=self.separate_profiles_var).pack(side=tk.LEFT, padx=(20, 0))
        
        # Control buttons
        control_frame = ttk.Frame(launch_frame)
        control_frame.grid(row=1, column=0, pady=(10, 0))
        
        self.launch_btn = ttk.Button(control_frame, text="Launch All Executables", 
                                    command=self.launch_all_executables, 
                                    style="Accent.TButton")
        self.launch_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.launch_selected_btn = ttk.Button(control_frame, text="Launch Selected", 
                                             command=self.launch_selected)
        self.launch_selected_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(control_frame, text="Save Configuration", 
                  command=self.save_config).pack(side=tk.LEFT, padx=(0, 10))
        
        # Status section
        status_frame = ttk.LabelFrame(main_frame, text="Execution Status", padding="15")
        status_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 0))
        status_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Status text with scrollbar
        status_text_frame = ttk.Frame(status_frame)
        status_text_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        status_text_frame.columnconfigure(0, weight=1)
        status_text_frame.rowconfigure(0, weight=1)
        
        self.status_text = tk.Text(status_text_frame, height=8, width=80, wrap=tk.WORD, 
                                  font=("Consolas", 9))
        status_scrollbar = ttk.Scrollbar(status_text_frame, orient=tk.VERTICAL, 
                                        command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=status_scrollbar.set)
        
        self.status_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        status_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Clear status button
        ttk.Button(status_frame, text="Clear Status", 
                  command=self.clear_status).grid(row=1, column=0, pady=(10, 0))
        
        # Load saved executables
        self.load_saved_executables()
        
        # Initial status
        self.update_status("🚀 Multi-Executable Launcher ready. Add executables to begin.")
        
    def apply_styling(self):
        """Apply modern styling"""
        style = ttk.Style()
        
        # Configure custom styles
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        
        # Set modern theme
        try:
            if sys.platform == "win32":
                style.theme_use('vista')
            else:
                style.theme_use('clam')
        except:
            style.theme_use('default')
    
    def add_executable(self):
        """Add single executable file"""
        filename = filedialog.askopenfilename(
            title="Select Executable File",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")],
            initialdir=os.getcwd()
        )
        if filename:
            self.add_executable_to_list(filename)
    
    def add_multiple_executables(self):
        """Add multiple executable files"""
        filenames = filedialog.askopenfilenames(
            title="Select Multiple Executable Files",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")],
            initialdir=os.getcwd()
        )
        for filename in filenames:
            self.add_executable_to_list(filename)
    
    def add_executable_to_list(self, filepath):
        """Add executable to the list with validation"""
        if filepath in self.executable_paths:
            self.update_status(f"⚠️ File already added: {os.path.basename(filepath)}")
            return
        
        if not os.path.exists(filepath):
            self.update_status(f"❌ File not found: {filepath}")
            return
        
        # Get file size
        try:
            size = os.path.getsize(filepath)
            size_str = self.format_file_size(size)
        except:
            size_str = "Unknown"
        
        # Determine status
        status = "✅ Ready" if os.path.isfile(filepath) else "❌ Invalid"
        
        # Add to internal list
        self.executable_paths.append(filepath)
        
        # Add to treeview
        self.exe_tree.insert("", "end", values=(filepath, size_str, status))
        
        self.update_status(f"➕ Added: {os.path.basename(filepath)}")
    
    def format_file_size(self, size_bytes):
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f} {size_names[i]}"
    
    def remove_selected(self):
        """Remove selected executable from list"""
        selected_items = self.exe_tree.selection()
        if not selected_items:
            messagebox.showwarning("Warning", "Please select an executable to remove.")
            return
        
        for item in selected_items:
            values = self.exe_tree.item(item, "values")
            if values:
                filepath = values[0]
                if filepath in self.executable_paths:
                    self.executable_paths.remove(filepath)
                    self.update_status(f"🗑️ Removed: {os.path.basename(filepath)}")
                self.exe_tree.delete(item)
    
    def clear_all(self):
        """Clear all executables"""
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all executables?"):
            self.executable_paths.clear()
            self.exe_tree.delete(*self.exe_tree.get_children())
            self.update_status("🧹 Cleared all executables")
    
    def launch_all_executables(self):
        """Launch all executables"""
        if not self.executable_paths:
            messagebox.showwarning("Warning", "No executables to launch. Please add some first.")
            return
        
        self.launch_executables(self.executable_paths)
    
    def launch_selected(self):
        """Launch only selected executables"""
        selected_items = self.exe_tree.selection()
        if not selected_items:
            messagebox.showwarning("Warning", "Please select executables to launch.")
            return
        
        selected_paths = []
        for item in selected_items:
            values = self.exe_tree.item(item, "values")
            if values:
                selected_paths.append(values[0])
        
        self.launch_executables(selected_paths)
    
    def launch_executables(self, paths):
        """Launch specified executables"""
        if not paths:
            return
        
        # Validate paths
        valid_paths = []
        for path in paths:
            if not os.path.exists(path):
                self.update_status(f"❌ File not found: {os.path.basename(path)}")
                continue
            if not os.path.isfile(path):
                self.update_status(f"❌ Not a file: {os.path.basename(path)}")
                continue
            valid_paths.append(path)
        
        if not valid_paths:
            messagebox.showerror("Error", "No valid executables to launch.")
            return
        
        # Disable launch buttons
        self.launch_btn.config(state="disabled")
        self.launch_selected_btn.config(state="disabled")
        
        # Launch in separate thread
        threading.Thread(target=self._launch_executables_thread, 
                        args=(valid_paths,), daemon=True).start()
    
    def _launch_executables_thread(self, paths):
        """Thread function to launch executables"""
        try:
            launch_delay = float(self.delay_var.get())
            use_separate_profiles = self.separate_profiles_var.get()
            
            self.update_status(f"🚀 Launching {len(paths)} executable(s)...")
            
            processes = []
            for i, path in enumerate(paths):
                try:
                    # Prepare command
                    cmd = [path]
                    
                    # Add profile separation for browsers if enabled
                    if use_separate_profiles and any(browser in path.lower() 
                                                   for browser in ['firefox', 'chrome', 'edge']):
                        if 'firefox' in path.lower():
                            cmd.extend(["-no-remote", "-P", f"Profile{i+1}"])
                        elif 'chrome' in path.lower():
                            cmd.extend([f"--user-data-dir=Profile{i+1}"])
                    
                    # Launch process
                    process = subprocess.Popen(cmd, 
                                             stdout=subprocess.PIPE, 
                                             stderr=subprocess.PIPE,
                                             creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
                    processes.append(process)
                    
                    filename = os.path.basename(path)
                    self.update_status(f"✅ {filename} launched (PID: {process.pid})")
                    
                    # Delay between launches
                    if i < len(paths) - 1 and launch_delay > 0:
                        import time
                        time.sleep(launch_delay)
                    
                except Exception as e:
                    filename = os.path.basename(path)
                    self.update_status(f"❌ Failed to launch {filename}: {str(e)}")
            
            success_count = len(processes)
            self.update_status(f"🎉 Launch complete! {success_count}/{len(paths)} executables started successfully")
            
        except Exception as e:
            self.update_status(f"💥 Launch error: {str(e)}")
        finally:
            # Re-enable launch buttons
            self.root.after(0, lambda: self.launch_btn.config(state="normal"))
            self.root.after(0, lambda: self.launch_selected_btn.config(state="normal"))
    
    def update_status(self, message):
        """Update status text with timestamp"""
        def _update():
            from datetime import datetime
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
            self.status_text.see(tk.END)
        
        if threading.current_thread() == threading.main_thread():
            _update()
        else:
            self.root.after(0, _update)
    
    def clear_status(self):
        """Clear status text"""
        self.status_text.delete(1.0, tk.END)
        self.update_status("📋 Status cleared")
    
    def save_config(self):
        """Save configuration to file"""
        config = {
            "executable_paths": self.executable_paths,
            "launch_delay": self.delay_var.get(),
            "use_separate_profiles": self.separate_profiles_var.get()
        }
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            self.update_status("💾 Configuration saved successfully")
            messagebox.showinfo("Success", "Configuration saved successfully!")
        except Exception as e:
            self.update_status(f"❌ Error saving configuration: {str(e)}")
            messagebox.showerror("Error", f"Failed to save configuration: {str(e)}")
    
    def load_config(self):
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Configuration loading error: {str(e)}")
        return {}
    
    def load_saved_executables(self):
        """Load saved executables into GUI"""
        config = self.load_config()
        if config:
            # Load executable paths
            saved_paths = config.get("executable_paths", [])
            for path in saved_paths:
                if os.path.exists(path):
                    self.add_executable_to_list(path)
            
            # Load settings
            self.delay_var.set(config.get("launch_delay", "0.5"))
            self.separate_profiles_var.set(config.get("use_separate_profiles", True))
            
            if saved_paths:
                self.update_status(f"📂 Loaded {len(saved_paths)} saved executables")

def main():
    root = tk.Tk()
    app = MultiExecutableLauncher(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()