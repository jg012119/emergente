"""
Script de configuración para instalar la aplicación
"""

import os
import sys
import subprocess

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False


def install_tesseract_windows():
    """Guía para instalar Tesseract en Windows"""
    print("🔧 INSTALACIÓN DE TESSERACT EN WINDOWS")
    print("=" * 50)
    print("1. Ve a: https://github.com/UB-Mannheim/tesseract/wiki")
    print("2. Descarga la versión más reciente para Windows")
    print("3. Ejecuta el instalador")
    print("4. Durante la instalación, asegúrate de:")
    print("   - Seleccionar 'Additional language data'")
    print("   - Elegir 'Spanish' en los idiomas")
    print("   - Marcar 'Add to PATH'")
    print("5. Reinicia tu terminal/IDE")
    print("\n📝 Nota: Si no puedes agregar al PATH, recuerda la ruta de instalación")
    print("   (normalmente: C:\\Program Files\\Tesseract-OCR)")


def install_tesseract_macos():
    """Guía para instalar Tesseract en macOS"""
    print("🔧 INSTALACIÓN DE TESSERACT EN MACOS")
    print("=" * 50)
    print("1. Instala Homebrew si no lo tienes:")
    print("   /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
    print("2. Instala Tesseract:")
    print("   brew install tesseract")
    print("3. Instala el paquete de idioma español:")
    print("   brew install tesseract-lang")


def install_tesseract_linux():
    """Guía para instalar Tesseract en Linux"""
    print("🔧 INSTALACIÓN DE TESSERACT EN LINUX")
    print("=" * 50)
    print("1. Actualiza el sistema:")
    print("   sudo apt update")
    print("2. Instala Tesseract:")
    print("   sudo apt install tesseract-ocr")
    print("3. Instala el paquete de idioma español:")
    print("   sudo apt install tesseract-ocr-spa")
    print("4. Verifica la instalación:")
    print("   tesseract --version")


def install_python_dependencies():
    """Instala las dependencias de Python"""
    print("📦 INSTALANDO DEPENDENCIAS DE PYTHON...")
    print("=" * 50)
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencias instaladas correctamente")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error al instalar dependencias: {e}")
        return False


def check_tesseract():
    """Verifica si Tesseract está instalado"""
    if not TESSERACT_AVAILABLE:
        print("❌ Tesseract no encontrado: pytesseract no está instalado")
        return False
    
    try:
        version = pytesseract.get_tesseract_version()
        print(f"✅ Tesseract encontrado: {version}")
        return True
    except Exception as e:
        print(f"❌ Tesseract no encontrado: {e}")
        return False


def main():
    """Función principal de configuración"""
    print("🚀 CONFIGURACIÓN DEL VALIDADOR DE FACTURAS")
    print("=" * 60)
    
    # Detectar sistema operativo
    if sys.platform.startswith('win'):
        os_name = "Windows"
        tesseract_guide = install_tesseract_windows
    elif sys.platform.startswith('darwin'):
        os_name = "macOS"
        tesseract_guide = install_tesseract_macos
    else:
        os_name = "Linux"
        tesseract_guide = install_tesseract_linux
    
    print(f"🖥️ Sistema detectado: {os_name}")
    print()
    
    # Instalar dependencias de Python
    if not install_python_dependencies():
        print("❌ No se pudieron instalar las dependencias de Python")
        return
    
    print()
    
    # Verificar Tesseract
    if check_tesseract():
        print("🎉 ¡Todo está listo! Puedes ejecutar la aplicación con:")
        print("   python main.py")
    else:
        print("⚠️ Tesseract OCR no está instalado")
        print()
        tesseract_guide()
        print()
        print("📋 DESPUÉS DE INSTALAR TESSERACT:")
        print("1. Reinicia tu terminal/IDE")
        print("2. Ejecuta: python setup.py (para verificar)")
        print("3. O ejecuta directamente: python main.py")


if __name__ == "__main__":
    main()
