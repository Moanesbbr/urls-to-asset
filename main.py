#!/usr/bin/env python3
"""
CSS to Blade Asset Converter with GUI
Converts CSS url(...) paths into Blade asset() calls
"""

import re
import shutil
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

# Detect any url(...)
URL_PATTERN = re.compile(
    r"""url\(\s*(?P<quote>['"]?)(?P<path>.*?)(?P=quote)\s*\)""",
    re.IGNORECASE
)

SKIP_SCHEME = re.compile(r'^(data:|https?:|//)', re.IGNORECASE)

def normalize_path(path: str) -> str:
    """Normalize path by removing leading ../, ./, or /"""
    p = path.replace('\\', '/').strip()
    
    if not p or '{{' in p or '}}' in p:
        return None
    
    if SKIP_SCHEME.match(p):
        return None
    
    p = re.sub(r'^(\.\./|\./)+', '', p)
    p = p.lstrip('/')
    
    if not p:
        return None
    
    return p

def repl(match: re.Match) -> str:
    original = match.group(0)
    path = match.group('path').strip()
    
    normalized = normalize_path(path)
    if not normalized:
        return original
    
    # Use raw string and format to avoid f-string brace escaping issues
    converted = "url('{{ asset('" + normalized + "') }}')"
    return converted

def process_css(text: str) -> str:
    return URL_PATTERN.sub(repl, text)

class CSSConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CSS to Blade Asset Converter")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        self.input_file = None
        self.output_file = None
        
        self.create_widgets()
        
    def create_widgets(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # Input file selection
        ttk.Label(main_frame, text="Input CSS File:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_entry = ttk.Entry(main_frame, width=50)
        self.input_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Browse...", command=self.browse_input).grid(row=0, column=2, padx=5, pady=5)
        
        # Output file selection
        ttk.Label(main_frame, text="Output File:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_entry = ttk.Entry(main_frame, width=50)
        self.output_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Browse...", command=self.browse_output).grid(row=1, column=2, padx=5, pady=5)
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Options", padding="10")
        options_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        self.inplace_var = tk.BooleanVar()
        self.backup_var = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(options_frame, text="Replace file in-place", 
                       variable=self.inplace_var, 
                       command=self.toggle_inplace).grid(row=0, column=0, sticky=tk.W, padx=5)
        
        self.backup_check = ttk.Checkbutton(options_frame, text="Create backup (.bak)", 
                                           variable=self.backup_var)
        self.backup_check.grid(row=0, column=1, sticky=tk.W, padx=20)
        
        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        ttk.Button(button_frame, text="Convert", command=self.convert, 
                  style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Preview", command=self.preview).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Log", command=self.clear_log).pack(side=tk.LEFT, padx=5)
        
        # Log area
        log_frame = ttk.LabelFrame(main_frame, text="Conversion Log", padding="5")
        log_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=20, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
    def toggle_inplace(self):
        if self.inplace_var.get():
            self.output_entry.config(state='disabled')
            self.backup_check.config(state='normal')
        else:
            self.output_entry.config(state='normal')
            self.backup_check.config(state='disabled')
    
    def browse_input(self):
        filename = filedialog.askopenfilename(
            title="Select CSS or Blade File",
            filetypes=[
                ("CSS/Blade Files", "*.css;*.blade.php"),
                ("CSS Files", "*.css"),
                ("Blade Files", "*.blade.php"),
                ("All Files", "*.*")
            ]
        )
        if filename:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, filename)
            self.input_file = Path(filename)
            self.log(f"Input file selected: {filename}")
    
    def browse_output(self):
        filename = filedialog.asksaveasfilename(
            title="Save Converted File As",
            defaultextension=".css",
            filetypes=[
                ("CSS Files", "*.css"),
                ("Blade Files", "*.blade.php"),
                ("All Files", "*.*")
            ]
        )
        if filename:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, filename)
            self.output_file = Path(filename)
            self.log(f"Output file selected: {filename}")
    
    def log(self, message):
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
    
    def preview(self):
        input_path = self.input_entry.get()
        if not input_path:
            messagebox.showwarning("No Input", "Please select an input file first.")
            return
        
        infile = Path(input_path)
        if not infile.exists():
            messagebox.showerror("File Not Found", f"Input file not found: {infile}")
            return
        
        try:
            self.status_var.set("Generating preview...")
            css_text = infile.read_text(encoding="utf-8")
            new_text = process_css(css_text)
            
            # Count conversions
            original_urls = len(URL_PATTERN.findall(css_text))
            converted_urls = new_text.count("{{ asset(")
            
            # Show preview in new window
            preview_window = tk.Toplevel(self.root)
            preview_window.title("Conversion Preview")
            preview_window.geometry("800x600")
            
            text_widget = scrolledtext.ScrolledText(preview_window, wrap=tk.WORD)
            text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            text_widget.insert(1.0, new_text)
            text_widget.config(state='disabled')
            
            info_label = ttk.Label(preview_window, 
                                  text=f"Found {original_urls} url() declarations | Converted {converted_urls} to asset() calls")
            info_label.pack(pady=5)
            
            self.log(f"Preview generated: {converted_urls} conversions from {original_urls} url() declarations")
            self.status_var.set("Preview ready")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error generating preview: {str(e)}")
            self.status_var.set("Preview failed")
    
    def convert(self):
        input_path = self.input_entry.get()
        if not input_path:
            messagebox.showwarning("No Input", "Please select an input file first.")
            return
        
        infile = Path(input_path)
        if not infile.exists():
            messagebox.showerror("File Not Found", f"Input file not found: {infile}")
            return
        
        try:
            self.status_var.set("Converting...")
            self.log("=" * 60)
            self.log("Starting conversion...")
            
            css_text = infile.read_text(encoding="utf-8")
            new_text = process_css(css_text)
            
            # Count conversions
            converted_count = new_text.count("{{ asset(")
            
            if self.inplace_var.get():
                # In-place replacement
                if self.backup_var.get():
                    backup = infile.with_suffix(infile.suffix + ".bak")
                    shutil.copy2(infile, backup)
                    self.log(f"✓ Backup created: {backup}")
                
                infile.write_text(new_text, encoding="utf-8")
                self.log(f"✓ File updated in-place: {infile}")
                self.log(f"✓ Converted {converted_count} url() paths to asset() calls")
                messagebox.showinfo("Success", f"File converted successfully!\n{converted_count} conversions made.")
                
            else:
                # Save to output file
                output_path = self.output_entry.get()
                if not output_path:
                    messagebox.showwarning("No Output", "Please select an output file or enable in-place mode.")
                    return
                
                outfile = Path(output_path)
                outfile.write_text(new_text, encoding="utf-8")
                self.log(f"✓ Wrote converted file: {outfile}")
                self.log(f"✓ Converted {converted_count} url() paths to asset() calls")
                messagebox.showinfo("Success", f"File converted successfully!\n{converted_count} conversions made.")
            
            self.status_var.set("Conversion complete")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error during conversion: {str(e)}")
            self.log(f"✗ Error: {str(e)}")
            self.status_var.set("Conversion failed")

def main():
    root = tk.Tk()
    app = CSSConverterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()