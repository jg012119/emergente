"""
Parser para extraer datos específicos de facturas
Identifica importes, impuestos, numeración y otros datos relevantes
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from ocr_processor import OCRProcessor


@dataclass
class InvoiceData:
    """Estructura para almacenar datos de la factura"""
    total_amount: Optional[float] = None
    subtotal: Optional[float] = None
    tax_amount: Optional[float] = None
    tax_rate: Optional[float] = None
    invoice_number: Optional[str] = None
    date: Optional[str] = None
    vendor_name: Optional[str] = None
    has_tax: bool = False
    raw_text: str = ""
    extracted_numbers: List[Tuple[str, float]] = None


class InvoiceParser:
    """Parser para extraer información de facturas"""
    
    def __init__(self):
        """Inicializa el parser"""
        self.ocr_processor = OCRProcessor()
        
        # Patrones para identificar diferentes elementos
        self.patterns = {
            'total': [
                r'total[:\s]*€?\s*(\d+[.,]\d{2})',
                r'importe\s+total[:\s]*€?\s*(\d+[.,]\d{2})',
                r'precio\s+total[:\s]*€?\s*(\d+[.,]\d{2})',
                r'total\s+€?\s*(\d+[.,]\d{2})',
                r'€\s*(\d+[.,]\d{2})\s*total',
            ],
            'subtotal': [
                r'subtotal[:\s]*€?\s*(\d+[.,]\d{2})',
                r'base\s+imponible[:\s]*€?\s*(\d+[.,]\d{2})',
                r'sin\s+impuestos[:\s]*€?\s*(\d+[.,]\d{2})',
                r'antes\s+de\s+impuestos[:\s]*€?\s*(\d+[.,]\d{2})',
            ],
            'tax': [
                r'iva[:\s]*€?\s*(\d+[.,]\d{2})',
                r'impuestos[:\s]*€?\s*(\d+[.,]\d{2})',
                r'(\d+[.,]\d{2})\s*€?\s*iva',
                r'(\d+[.,]\d{2})\s*€?\s*impuestos',
            ],
            'tax_rate': [
                r'iva\s+(\d+[.,]\d+)\s*%',
                r'(\d+[.,]\d+)\s*%\s*iva',
                r'impuestos\s+(\d+[.,]\d+)\s*%',
                r'(\d+[.,]\d+)\s*%\s*impuestos',
            ],
            'invoice_number': [
                r'factura\s*n[ºo°]?[:\s]*([A-Z0-9\-/]+)',
                r'n[ºo°]?\s*factura[:\s]*([A-Z0-9\-/]+)',
                r'número[:\s]*([A-Z0-9\-/]+)',
                r'numero[:\s]*([A-Z0-9\-/]+)',
                r'ref[:\s]*([A-Z0-9\-/]+)',
                r'referencia[:\s]*([A-Z0-9\-/]+)',
            ],
            'date': [
                r'fecha[:\s]*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',
                r'(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',
                r'(\d{1,2}\s+de\s+\w+\s+de\s+\d{4})',
            ]
        }
    
    def parse_invoice(self, image_path: str) -> InvoiceData:
        """
        Parsea una factura desde una imagen
        
        Args:
            image_path: Ruta de la imagen de la factura
            
        Returns:
            Datos extraídos de la factura
        """
        # Extraer texto usando OCR
        text = self.ocr_processor.extract_text(image_path)
        
        # Crear objeto de datos de factura
        invoice_data = InvoiceData(raw_text=text)
        
        # Extraer números del texto
        invoice_data.extracted_numbers = self.ocr_processor.find_numbers_in_text(text)
        
        # Parsear diferentes elementos
        invoice_data.total_amount = self._extract_total(text)
        invoice_data.subtotal = self._extract_subtotal(text)
        invoice_data.tax_amount = self._extract_tax_amount(text)
        invoice_data.tax_rate = self._extract_tax_rate(text)
        invoice_data.invoice_number = self._extract_invoice_number(text)
        invoice_data.date = self._extract_date(text)
        invoice_data.vendor_name = self._extract_vendor_name(text)
        
        # Determinar si tiene impuestos
        invoice_data.has_tax = self._determine_tax_presence(text, invoice_data)
        
        return invoice_data
    
    def _extract_total(self, text: str) -> Optional[float]:
        """Extrae el importe total de la factura"""
        text_lower = text.lower()
        
        for pattern in self.patterns['total']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                amount_str = match.group(1).replace(',', '.')
                try:
                    return float(amount_str)
                except ValueError:
                    continue
        
        # Si no encuentra patrón específico, buscar el número más grande
        numbers = self.ocr_processor.find_numbers_in_text(text)
        if numbers:
            # Buscar el número más grande (probablemente el total)
            max_number = max(numbers, key=lambda x: x[1])
            return max_number[1]
        
        return None
    
    def _extract_subtotal(self, text: str) -> Optional[float]:
        """Extrae el subtotal (base imponible)"""
        text_lower = text.lower()
        
        for pattern in self.patterns['subtotal']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                amount_str = match.group(1).replace(',', '.')
                try:
                    return float(amount_str)
                except ValueError:
                    continue
        
        return None
    
    def _extract_tax_amount(self, text: str) -> Optional[float]:
        """Extrae el monto de impuestos"""
        text_lower = text.lower()
        
        for pattern in self.patterns['tax']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                amount_str = match.group(1).replace(',', '.')
                try:
                    return float(amount_str)
                except ValueError:
                    continue
        
        return None
    
    def _extract_tax_rate(self, text: str) -> Optional[float]:
        """Extrae la tasa de impuestos"""
        text_lower = text.lower()
        
        for pattern in self.patterns['tax_rate']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                rate_str = match.group(1).replace(',', '.')
                try:
                    return float(rate_str)
                except ValueError:
                    continue
        
        return None
    
    def _extract_invoice_number(self, text: str) -> Optional[str]:
        """Extrae el número de factura"""
        text_lower = text.lower()
        
        for pattern in self.patterns['invoice_number']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                number = match.group(1).strip()
                if number and len(number) > 2:
                    return number.upper()
        
        return None
    
    def _extract_date(self, text: str) -> Optional[str]:
        """Extrae la fecha de la factura"""
        for pattern in self.patterns['date']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                date = match.group(1).strip()
                if date:
                    return date
        
        return None
    
    def _extract_vendor_name(self, text: str) -> Optional[str]:
        """Extrae el nombre del vendedor/proveedor"""
        lines = self.ocr_processor.get_text_lines(text)
        
        # Buscar líneas que parezcan nombres de empresa
        for line in lines[:10]:  # Solo las primeras 10 líneas
            line_clean = line.strip()
            if len(line_clean) > 5 and len(line_clean) < 50:
                # Si no contiene números y tiene caracteres alfabéticos
                if not re.search(r'\d', line_clean) and re.search(r'[a-zA-Z]', line_clean):
                    return line_clean
        
        return None
    
    def _determine_tax_presence(self, text: str, invoice_data: InvoiceData) -> bool:
        """Determina si la factura incluye impuestos"""
        text_lower = text.lower()
        
        # Indicadores de que hay impuestos
        tax_indicators = ['iva', 'impuestos', 'tax', 'vat']
        no_tax_indicators = ['sin impuestos', 'sin iva', 'exento', 'exenta']
        
        # Verificar indicadores positivos
        for indicator in tax_indicators:
            if indicator in text_lower:
                return True
        
        # Verificar indicadores negativos
        for indicator in no_tax_indicators:
            if indicator in text_lower:
                return False
        
        # Si hay datos de impuestos extraídos
        if invoice_data.tax_amount or invoice_data.tax_rate:
            return True
        
        return False
    
    def get_validation_summary(self, invoice_data: InvoiceData) -> Dict[str, any]:
        """
        Genera un resumen de validación de los datos extraídos
        
        Args:
            invoice_data: Datos de la factura
            
        Returns:
            Diccionario con resumen de validación
        """
        summary = {
            'has_total': invoice_data.total_amount is not None,
            'has_subtotal': invoice_data.subtotal is not None,
            'has_tax_info': invoice_data.tax_amount is not None or invoice_data.tax_rate is not None,
            'has_invoice_number': invoice_data.invoice_number is not None,
            'has_date': invoice_data.date is not None,
            'has_vendor': invoice_data.vendor_name is not None,
            'tax_presence': invoice_data.has_tax,
            'extracted_numbers_count': len(invoice_data.extracted_numbers) if invoice_data.extracted_numbers else 0,
            'confidence_score': self._calculate_confidence_score(invoice_data)
        }
        
        return summary
    
    def _calculate_confidence_score(self, invoice_data: InvoiceData) -> float:
        """Calcula un score de confianza para los datos extraídos"""
        score = 0.0
        max_score = 10.0
        
        # Puntos por cada elemento encontrado
        if invoice_data.total_amount:
            score += 3.0
        if invoice_data.invoice_number:
            score += 2.0
        if invoice_data.date:
            score += 1.5
        if invoice_data.vendor_name:
            score += 1.5
        if invoice_data.has_tax and (invoice_data.tax_amount or invoice_data.tax_rate):
            score += 1.0
        if invoice_data.subtotal:
            score += 1.0
        
        return (score / max_score) * 100
