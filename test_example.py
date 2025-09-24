"""
Script de ejemplo para probar la funcionalidad de validación de facturas
Sin necesidad de interfaz gráfica
"""

import os
from invoice_parser import InvoiceParser
from validator import InvoiceValidator


def test_invoice_processing(image_path: str):
    """
    Prueba el procesamiento de una factura
    
    Args:
        image_path: Ruta de la imagen de la factura
    """
    print(f"🔍 Procesando factura: {image_path}")
    print("=" * 50)
    
    try:
        # Crear parser y validador
        parser = InvoiceParser()
        validator = InvoiceValidator()
        
        # Parsear factura
        print("📄 Extrayendo datos de la factura...")
        invoice_data = parser.parse_invoice(image_path)
        
        # Mostrar datos extraídos
        print("\n📋 DATOS EXTRAÍDOS:")
        print(f"  • Importe total: €{invoice_data.total_amount}" if invoice_data.total_amount else "  • Importe total: No identificado")
        print(f"  • Subtotal: €{invoice_data.subtotal}" if invoice_data.subtotal else "  • Subtotal: No identificado")
        print(f"  • Impuestos: €{invoice_data.tax_amount}" if invoice_data.tax_amount else "  • Impuestos: No identificado")
        print(f"  • Tasa de impuestos: {invoice_data.tax_rate}%" if invoice_data.tax_rate else "  • Tasa de impuestos: No identificado")
        print(f"  • Incluye impuestos: {'Sí' if invoice_data.has_tax else 'No'}")
        print(f"  • Número de factura: {invoice_data.invoice_number}" if invoice_data.invoice_number else "  • Número de factura: No identificado")
        print(f"  • Fecha: {invoice_data.date}" if invoice_data.date else "  • Fecha: No identificada")
        print(f"  • Proveedor: {invoice_data.vendor_name}" if invoice_data.vendor_name else "  • Proveedor: No identificado")
        
        # Mostrar números encontrados
        if invoice_data.extracted_numbers:
            print(f"\n🔢 NÚMEROS ENCONTRADOS ({len(invoice_data.extracted_numbers)}):")
            for i, (text, value) in enumerate(invoice_data.extracted_numbers[:10], 1):
                print(f"  {i}. {text} → {value}")
            if len(invoice_data.extracted_numbers) > 10:
                print(f"  ... y {len(invoice_data.extracted_numbers) - 10} más")
        
        # Validar factura
        print("\n✅ VALIDANDO FACTURA...")
        validation_result = validator.validate_invoice(invoice_data)
        
        # Mostrar resultado de validación
        status = "✅ VÁLIDA" if validation_result.is_valid else "❌ INVÁLIDA"
        print(f"\nEstado: {status}")
        print(f"Score de validación: {validation_result.score:.1f}/100")
        
        if validation_result.errors:
            print("\n🚨 ERRORES:")
            for i, error in enumerate(validation_result.errors, 1):
                print(f"  {i}. {error}")
        
        if validation_result.warnings:
            print("\n⚠️ ADVERTENCIAS:")
            for i, warning in enumerate(validation_result.warnings, 1):
                print(f"  {i}. {warning}")
        
        # Mostrar texto OCR
        print(f"\n🔤 TEXTO OCR EXTRAÍDO:")
        print("-" * 30)
        print(invoice_data.raw_text[:500] + "..." if len(invoice_data.raw_text) > 500 else invoice_data.raw_text)
        
        return validation_result.is_valid
        
    except Exception as e:
        print(f"❌ Error al procesar la factura: {e}")
        return False


def main():
    """Función principal para pruebas"""
    print("🧪 MODO DE PRUEBA - Validador de Facturas")
    print("=" * 50)
    
    # Solicitar ruta de imagen
    image_path = input("📁 Ingresa la ruta de la imagen de factura (o presiona Enter para salir): ").strip()
    
    if not image_path:
        print("👋 Saliendo...")
        return
    
    if not os.path.exists(image_path):
        print(f"❌ El archivo no existe: {image_path}")
        return
    
    # Procesar factura
    is_valid = test_invoice_processing(image_path)
    
    print("\n" + "=" * 50)
    print(f"🏁 RESULTADO FINAL: {'✅ FACTURA VÁLIDA' if is_valid else '❌ FACTURA INVÁLIDA'}")
    print("=" * 50)


if __name__ == "__main__":
    main()
