"""
Aplicación principal para el validador de facturas con OCR
Punto de entrada de la aplicación
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox
import subprocess

def check_dependencies():
    """Verifica que las dependencias estén instaladas"""
    try:
        import cv2
        import numpy as np
        from PIL import Image
        import pytesseract
        return True
    except ImportError as e:
        return False, str(e)

def check_tesseract():
    """Verifica que Tesseract esté instalado"""
    try:
        import pytesseract
        # Intentar ejecutar tesseract
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False

def install_dependencies():
    """Instala las dependencias faltantes"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        return True
    except subprocess.CalledProcessError:
        return False

def show_setup_guide():
    """Muestra guía de configuración"""
    message = """
🔧 CONFIGURACIÓN NECESARIA

Para usar esta aplicación necesitas:

1. 📦 INSTALAR DEPENDENCIAS:
   Ejecuta en la terminal:
   pip install -r requirements.txt

2. 🔍 INSTALAR TESSERACT OCR:
   
   Windows:
   - Descarga desde: https://github.com/UB-Mannheim/tesseract/wiki
   - Instala y agrega al PATH del sistema
   
   macOS:
   - brew install tesseract
   
   Linux:
   - sudo apt-get install tesseract-ocr
   - sudo apt-get install tesseract-ocr-spa (para español)

3. 🚀 EJECUTAR LA APLICACIÓN:
   python main.py

¿Quieres que intente instalar las dependencias automáticamente?
    """
    
    root = tk.Tk()
    root.withdraw()  # Ocultar ventana principal
    
    result = messagebox.askyesno("Configuración Requerida", message)
    
    if result:
        messagebox.showinfo("Instalando", "Instalando dependencias... Esto puede tomar unos minutos.")
        if install_dependencies():
            messagebox.showinfo("Éxito", "Dependencias instaladas correctamente.\nReinicia la aplicación.")
        else:
            messagebox.showerror("Error", "No se pudieron instalar las dependencias.\nInstálalas manualmente con: pip install -r requirements.txt")
    
    root.destroy()

def main():
    """Función principal"""
    print("🔍 Iniciando Validador de Facturas con OCR...")
    
    # Verificar dependencias de Python
    deps_ok = check_dependencies()
    if not deps_ok:
        print("❌ Faltan dependencias de Python")
        show_setup_guide()
        return
    
    # Verificar Tesseract
    tesseract_ok = check_tesseract()
    if not tesseract_ok:
        print("❌ Tesseract OCR no está instalado o no está en el PATH")
        show_setup_guide()
        return
    
    print("✅ Todas las dependencias están instaladas")
    print("🚀 Iniciando interfaz gráfica...")
    
    # Importar y ejecutar la GUI
    try:
        from gui import main as gui_main
        gui_main()
    except Exception as e:
        print(f"❌ Error al iniciar la aplicación: {e}")
        
        # Mostrar error en ventana
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Error", f"Error al iniciar la aplicación:\n{str(e)}")
        root.destroy()

if __name__ == "__main__":
    main()
