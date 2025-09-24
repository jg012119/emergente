"""
Interfaz gráfica para la aplicación de validación de facturas
Usa tkinter para crear una interfaz fácil de usar
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
from PIL import Image, ImageTk
import os
from typing import Optional
from invoice_parser import InvoiceParser, InvoiceData
from validator import InvoiceValidator, ValidationResult


class InvoiceValidatorGUI:
    """Interfaz gráfica principal para la aplicación"""
    
    def __init__(self, root):
        """Inicializa la interfaz gráfica"""
        self.root = root
        self.root.title("Validador de Facturas - OCR")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Componentes principales
        self.parser = InvoiceParser()
        self.validator = InvoiceValidator()
        self.current_image_path: Optional[str] = None
        self.current_invoice_data: Optional[InvoiceData] = None
        self.current_validation_result: Optional[ValidationResult] = None
        
        # Configurar estilo
        self.setup_styles()
        
        # Crear interfaz
        self.create_widgets()
        
        # Configurar drag & drop (básico)
        self.setup_drag_drop()
    
    def setup_styles(self):
        """Configura los estilos de la interfaz"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configurar colores
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#2c3e50')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), foreground='#34495e')
        style.configure('Success.TLabel', foreground='#27ae60')
        style.configure('Error.TLabel', foreground='#e74c3c')
        style.configure('Warning.TLabel', foreground='#f39c12')
    
    def create_widgets(self):
        """Crea todos los widgets de la interfaz"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Título
        title_label = ttk.Label(main_frame, text="🔍 Validador de Facturas con OCR", style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Frame de controles
        controls_frame = ttk.Frame(main_frame)
        controls_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        controls_frame.columnconfigure(1, weight=1)
        
        # Botón para seleccionar imagen
        self.select_button = ttk.Button(controls_frame, text="📁 Seleccionar Factura", 
                                       command=self.select_image)
        self.select_button.grid(row=0, column=0, padx=(0, 10))
        
        # Label para mostrar archivo seleccionado
        self.file_label = ttk.Label(controls_frame, text="Ningún archivo seleccionado")
        self.file_label.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Botón para procesar
        self.process_button = ttk.Button(controls_frame, text="⚡ Procesar Factura", 
                                        command=self.process_invoice, state='disabled')
        self.process_button.grid(row=0, column=2, padx=(10, 0))
        
        # Frame principal con dos columnas
        content_frame = ttk.Frame(main_frame)
        content_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        content_frame.rowconfigure(0, weight=1)
        
        # Panel izquierdo - Vista previa de imagen
        left_frame = ttk.LabelFrame(content_frame, text="📷 Vista Previa", padding="10")
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        self.image_label = ttk.Label(left_frame, text="Selecciona una imagen de factura para comenzar")
        self.image_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        left_frame.rowconfigure(0, weight=1)
        left_frame.columnconfigure(0, weight=1)
        
        # Panel derecho - Resultados
        right_frame = ttk.LabelFrame(content_frame, text="📊 Resultados", padding="10")
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        right_frame.rowconfigure(0, weight=1)
        right_frame.columnconfigure(0, weight=1)
        
        # Notebook para diferentes pestañas de resultados
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Pestaña de datos extraídos
        self.data_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.data_frame, text="📋 Datos Extraídos")
        
        self.data_text = scrolledtext.ScrolledText(self.data_frame, wrap=tk.WORD, height=15)
        self.data_text.pack(fill=tk.BOTH, expand=True)
        
        # Pestaña de validación
        self.validation_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.validation_frame, text="✅ Validación")
        
        self.validation_text = scrolledtext.ScrolledText(self.validation_frame, wrap=tk.WORD, height=15)
        self.validation_text.pack(fill=tk.BOTH, expand=True)
        
        # Pestaña de texto OCR
        self.ocr_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.ocr_frame, text="🔤 Texto OCR")
        
        self.ocr_text = scrolledtext.ScrolledText(self.ocr_frame, wrap=tk.WORD, height=15)
        self.ocr_text.pack(fill=tk.BOTH, expand=True)
        
        # Barra de progreso
        self.progress_frame = ttk.Frame(main_frame)
        self.progress_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.progress_bar = ttk.Progressbar(self.progress_frame, mode='indeterminate')
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E))
        self.progress_frame.columnconfigure(0, weight=1)
        
        self.status_label = ttk.Label(self.progress_frame, text="Listo")
        self.status_label.grid(row=0, column=1, padx=(10, 0))
        
        # Inicializar texto
        self.update_data_display("No hay datos para mostrar")
        self.update_validation_display("No hay validación para mostrar")
        self.update_ocr_display("No hay texto OCR para mostrar")
    
    def setup_drag_drop(self):
        """Configura funcionalidad básica de drag & drop"""
        # Por simplicidad, solo implementamos selección de archivo
        # En una implementación más avanzada se podría agregar drag & drop real
        pass
    
    def select_image(self):
        """Abre diálogo para seleccionar imagen"""
        file_types = [
            ('Imágenes', '*.png *.jpg *.jpeg *.bmp *.tiff *.gif'),
            ('Todos los archivos', '*.*')
        ]
        
        file_path = filedialog.askopenfilename(
            title="Seleccionar imagen de factura",
            filetypes=file_types
        )
        
        if file_path:
            self.current_image_path = file_path
            self.file_label.config(text=f"📄 {os.path.basename(file_path)}")
            self.process_button.config(state='normal')
            self.load_image_preview(file_path)
    
    def load_image_preview(self, image_path: str):
        """Carga y muestra vista previa de la imagen"""
        try:
            # Cargar imagen
            image = Image.open(image_path)
            
            # Redimensionar para vista previa (máximo 300x300)
            image.thumbnail((300, 300), Image.Resampling.LANCZOS)
            
            # Convertir para tkinter
            photo = ImageTk.PhotoImage(image)
            
            # Actualizar label
            self.image_label.config(image=photo, text="")
            self.image_label.image = photo  # Mantener referencia
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {str(e)}")
            self.image_label.config(image="", text="❌ Error al cargar imagen")
    
    def process_invoice(self):
        """Procesa la factura en un hilo separado"""
        if not self.current_image_path:
            messagebox.showerror("Error", "Por favor selecciona una imagen primero")
            return
        
        # Deshabilitar botón y mostrar progreso
        self.process_button.config(state='disabled')
        self.progress_bar.start()
        self.status_label.config(text="Procesando...")
        
        # Procesar en hilo separado
        thread = threading.Thread(target=self._process_invoice_thread)
        thread.daemon = True
        thread.start()
    
    def _process_invoice_thread(self):
        """Procesa la factura en un hilo separado"""
        try:
            # Parsear factura
            self.current_invoice_data = self.parser.parse_invoice(self.current_image_path)
            
            # Validar factura
            self.current_validation_result = self.validator.validate_invoice(self.current_invoice_data)
            
            # Actualizar interfaz en el hilo principal
            self.root.after(0, self._update_results)
            
        except Exception as e:
            self.root.after(0, lambda: self._show_error(f"Error al procesar factura: {str(e)}"))
        finally:
            self.root.after(0, self._processing_finished)
    
    def _update_results(self):
        """Actualiza la interfaz con los resultados"""
        if self.current_invoice_data and self.current_validation_result:
            # Actualizar pestaña de datos extraídos
            data_text = self._format_invoice_data(self.current_invoice_data)
            self.update_data_display(data_text)
            
            # Actualizar pestaña de validación
            validation_text = self.validator.get_validation_report(self.current_validation_result)
            self.update_validation_display(validation_text)
            
            # Actualizar pestaña de texto OCR
            self.update_ocr_display(self.current_invoice_data.raw_text)
            
            # Mostrar mensaje de éxito
            status = "✅ Válida" if self.current_validation_result.is_valid else "❌ Inválida"
            self.status_label.config(text=f"Procesado - {status} (Score: {self.current_validation_result.score:.1f}/100)")
    
    def _processing_finished(self):
        """Se ejecuta cuando termina el procesamiento"""
        self.progress_bar.stop()
        self.process_button.config(state='normal')
    
    def _show_error(self, message: str):
        """Muestra un error"""
        self.progress_bar.stop()
        self.process_button.config(state='normal')
        self.status_label.config(text="Error")
        messagebox.showerror("Error", message)
    
    def _format_invoice_data(self, invoice_data: InvoiceData) -> str:
        """Formatea los datos de la factura para mostrar"""
        lines = []
        lines.append("=== DATOS EXTRAÍDOS DE LA FACTURA ===\n")
        
        # Información básica
        lines.append("💰 IMPORTES:")
        if invoice_data.total_amount:
            lines.append(f"  • Total: €{invoice_data.total_amount:.2f}")
        else:
            lines.append("  • Total: No identificado")
        
        if invoice_data.subtotal:
            lines.append(f"  • Subtotal: €{invoice_data.subtotal:.2f}")
        else:
            lines.append("  • Subtotal: No identificado")
        
        if invoice_data.tax_amount:
            lines.append(f"  • Impuestos: €{invoice_data.tax_amount:.2f}")
        
        if invoice_data.tax_rate:
            lines.append(f"  • Tasa de impuestos: {invoice_data.tax_rate}%")
        
        lines.append(f"  • Incluye impuestos: {'Sí' if invoice_data.has_tax else 'No'}")
        
        lines.append("\n📄 INFORMACIÓN DE LA FACTURA:")
        if invoice_data.invoice_number:
            lines.append(f"  • Número: {invoice_data.invoice_number}")
        else:
            lines.append("  • Número: No identificado")
        
        if invoice_data.date:
            lines.append(f"  • Fecha: {invoice_data.date}")
        else:
            lines.append("  • Fecha: No identificada")
        
        if invoice_data.vendor_name:
            lines.append(f"  • Proveedor: {invoice_data.vendor_name}")
        else:
            lines.append("  • Proveedor: No identificado")
        
        # Números extraídos
        if invoice_data.extracted_numbers:
            lines.append(f"\n🔢 NÚMEROS ENCONTRADOS ({len(invoice_data.extracted_numbers)}):")
            for text, value in invoice_data.extracted_numbers[:10]:  # Mostrar máximo 10
                lines.append(f"  • {text} → {value}")
            if len(invoice_data.extracted_numbers) > 10:
                lines.append(f"  ... y {len(invoice_data.extracted_numbers) - 10} más")
        
        return "\n".join(lines)
    
    def update_data_display(self, text: str):
        """Actualiza el display de datos extraídos"""
        self.data_text.delete(1.0, tk.END)
        self.data_text.insert(1.0, text)
    
    def update_validation_display(self, text: str):
        """Actualiza el display de validación"""
        self.validation_text.delete(1.0, tk.END)
        self.validation_text.insert(1.0, text)
    
    def update_ocr_display(self, text: str):
        """Actualiza el display de texto OCR"""
        self.ocr_text.delete(1.0, tk.END)
        self.ocr_text.insert(1.0, text if text else "No se pudo extraer texto")


def main():
    """Función principal para ejecutar la aplicación"""
    root = tk.Tk()
    app = InvoiceValidatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
