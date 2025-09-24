"""
Módulo de validación para verificar cálculos y coherencia de facturas
Valida importes, impuestos, numeración y otros aspectos de las facturas
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from invoice_parser import InvoiceData


@dataclass
class ValidationResult:
    """Resultado de la validación de una factura"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    score: float
    details: Dict[str, any]


class InvoiceValidator:
    """Validador de facturas con múltiples criterios"""
    
    def __init__(self):
        """Inicializa el validador"""
        self.tolerance = 0.01  # Tolerancia para comparaciones de números decimales
        
    def validate_invoice(self, invoice_data: InvoiceData) -> ValidationResult:
        """
        Valida una factura completa
        
        Args:
            invoice_data: Datos de la factura a validar
            
        Returns:
            Resultado de la validación
        """
        errors = []
        warnings = []
        details = {}
        
        # Validar importe total
        total_validation = self._validate_total_amount(invoice_data)
        errors.extend(total_validation['errors'])
        warnings.extend(total_validation['warnings'])
        details['total_validation'] = total_validation
        
        # Validar impuestos
        tax_validation = self._validate_tax_calculations(invoice_data)
        errors.extend(tax_validation['errors'])
        warnings.extend(tax_validation['warnings'])
        details['tax_validation'] = tax_validation
        
        # Validar numeración
        number_validation = self._validate_invoice_number(invoice_data)
        errors.extend(number_validation['errors'])
        warnings.extend(number_validation['warnings'])
        details['number_validation'] = number_validation
        
        # Validar coherencia general
        consistency_validation = self._validate_consistency(invoice_data)
        errors.extend(consistency_validation['errors'])
        warnings.extend(consistency_validation['warnings'])
        details['consistency_validation'] = consistency_validation
        
        # Validar formato de fecha
        date_validation = self._validate_date_format(invoice_data)
        errors.extend(date_validation['errors'])
        warnings.extend(date_validation['warnings'])
        details['date_validation'] = date_validation
        
        # Calcular score de validación
        score = self._calculate_validation_score(invoice_data, errors, warnings)
        
        # Determinar si es válida (sin errores críticos)
        is_valid = len(errors) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            score=score,
            details=details
        )
    
    def _validate_total_amount(self, invoice_data: InvoiceData) -> Dict[str, List[str]]:
        """Valida el importe total de la factura"""
        errors = []
        warnings = []
        
        if invoice_data.total_amount is None:
            errors.append("No se pudo identificar el importe total de la factura")
            return {'errors': errors, 'warnings': warnings}
        
        # Verificar que el total sea positivo
        if invoice_data.total_amount <= 0:
            errors.append("El importe total debe ser mayor que cero")
        
        # Verificar que el total tenga sentido (no sea excesivamente alto)
        if invoice_data.total_amount > 1000000:
            warnings.append("El importe total parece excesivamente alto")
        
        # Verificar formato decimal
        if invoice_data.total_amount != round(invoice_data.total_amount, 2):
            warnings.append("El importe total tiene más de 2 decimales")
        
        return {'errors': errors, 'warnings': warnings}
    
    def _validate_tax_calculations(self, invoice_data: InvoiceData) -> Dict[str, List[str]]:
        """Valida los cálculos de impuestos"""
        errors = []
        warnings = []
        
        # Si hay información de impuestos
        if invoice_data.has_tax:
            # Verificar que tenemos subtotal y total
            if invoice_data.subtotal is None:
                warnings.append("No se pudo identificar el subtotal para validar impuestos")
                return {'errors': errors, 'warnings': warnings}
            
            # Calcular impuestos esperados
            expected_tax = invoice_data.total_amount - invoice_data.subtotal
            
            # Verificar que el subtotal sea menor que el total
            if invoice_data.subtotal >= invoice_data.total_amount:
                errors.append("El subtotal debe ser menor que el importe total")
            
            # Si tenemos el monto de impuestos declarado
            if invoice_data.tax_amount is not None:
                # Verificar que coincida con la diferencia
                if not self._numbers_equal(expected_tax, invoice_data.tax_amount):
                    errors.append(f"El monto de impuestos declarado ({invoice_data.tax_amount}) no coincide con la diferencia entre total y subtotal ({expected_tax:.2f})")
            
            # Si tenemos la tasa de impuestos
            if invoice_data.tax_rate is not None:
                # Verificar que sea una tasa razonable
                if not (0 <= invoice_data.tax_rate <= 50):
                    errors.append(f"La tasa de impuestos ({invoice_data.tax_rate}%) no parece válida")
                
                # Calcular impuestos esperados con la tasa
                expected_tax_by_rate = invoice_data.subtotal * (invoice_data.tax_rate / 100)
                expected_total = invoice_data.subtotal + expected_tax_by_rate
                
                # Verificar que el total calculado coincida
                if not self._numbers_equal(invoice_data.total_amount, expected_total):
                    warnings.append(f"El total calculado con la tasa de impuestos ({expected_total:.2f}) no coincide con el total declarado ({invoice_data.total_amount})")
        
        # Si no hay información de impuestos, verificar que no haya indicios
        else:
            if invoice_data.tax_amount is not None or invoice_data.tax_rate is not None:
                warnings.append("Se encontró información de impuestos pero la factura indica que no los tiene")
        
        return {'errors': errors, 'warnings': warnings}
    
    def _validate_invoice_number(self, invoice_data: InvoiceData) -> Dict[str, List[str]]:
        """Valida el número de factura"""
        errors = []
        warnings = []
        
        if invoice_data.invoice_number is None:
            warnings.append("No se pudo identificar el número de factura")
            return {'errors': errors, 'warnings': warnings}
        
        # Verificar longitud mínima
        if len(invoice_data.invoice_number) < 3:
            errors.append("El número de factura es demasiado corto")
        
        # Verificar longitud máxima
        if len(invoice_data.invoice_number) > 50:
            warnings.append("El número de factura es muy largo")
        
        # Verificar formato (debe tener al menos algunos números)
        if not re.search(r'\d', invoice_data.invoice_number):
            errors.append("El número de factura debe contener al menos un dígito")
        
        # Verificar caracteres válidos
        if not re.match(r'^[A-Z0-9\-/\.]+$', invoice_data.invoice_number):
            warnings.append("El número de factura contiene caracteres inusuales")
        
        return {'errors': errors, 'warnings': warnings}
    
    def _validate_consistency(self, invoice_data: InvoiceData) -> Dict[str, List[str]]:
        """Valida la coherencia general de los datos"""
        errors = []
        warnings = []
        
        # Verificar que tenemos números extraídos
        if not invoice_data.extracted_numbers or len(invoice_data.extracted_numbers) == 0:
            errors.append("No se pudieron extraer números de la factura")
            return {'errors': errors, 'warnings': warnings}
        
        # Verificar que el total extraído esté entre los números encontrados
        if invoice_data.total_amount is not None:
            total_found = False
            for _, number in invoice_data.extracted_numbers:
                if self._numbers_equal(number, invoice_data.total_amount):
                    total_found = True
                    break
            
            if not total_found:
                warnings.append("El importe total no coincide exactamente con ningún número extraído del texto")
        
        # Verificar coherencia de fechas
        if invoice_data.date:
            if not self._is_valid_date_format(invoice_data.date):
                warnings.append("El formato de fecha no es estándar")
        
        return {'errors': errors, 'warnings': warnings}
    
    def _validate_date_format(self, invoice_data: InvoiceData) -> Dict[str, List[str]]:
        """Valida el formato de la fecha"""
        errors = []
        warnings = []
        
        if invoice_data.date is None:
            warnings.append("No se pudo identificar la fecha de la factura")
            return {'errors': errors, 'warnings': warnings}
        
        # Patrones de fecha válidos
        date_patterns = [
            r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}',  # DD/MM/YYYY o DD-MM-YYYY
            r'\d{1,2}\s+de\s+\w+\s+de\s+\d{4}',  # DD de mes de YYYY
        ]
        
        valid_format = False
        for pattern in date_patterns:
            if re.match(pattern, invoice_data.date):
                valid_format = True
                break
        
        if not valid_format:
            warnings.append("El formato de fecha no es reconocido")
        
        return {'errors': errors, 'warnings': warnings}
    
    def _numbers_equal(self, a: float, b: float, tolerance: Optional[float] = None) -> bool:
        """Compara dos números flotantes con tolerancia"""
        if tolerance is None:
            tolerance = self.tolerance
        return abs(a - b) <= tolerance
    
    def _is_valid_date_format(self, date_str: str) -> bool:
        """Verifica si el formato de fecha es válido"""
        date_patterns = [
            r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}',
            r'\d{1,2}\s+de\s+\w+\s+de\s+\d{4}',
        ]
        
        for pattern in date_patterns:
            if re.match(pattern, date_str):
                return True
        
        return False
    
    def _calculate_validation_score(self, invoice_data: InvoiceData, errors: List[str], warnings: List[str]) -> float:
        """Calcula un score de validación de 0 a 100"""
        base_score = 100.0
        
        # Penalizar errores (más grave)
        error_penalty = len(errors) * 20
        
        # Penalizar warnings (menos grave)
        warning_penalty = len(warnings) * 5
        
        # Penalizar datos faltantes
        missing_data_penalty = 0
        if invoice_data.total_amount is None:
            missing_data_penalty += 15
        if invoice_data.invoice_number is None:
            missing_data_penalty += 10
        if invoice_data.date is None:
            missing_data_penalty += 5
        
        final_score = base_score - error_penalty - warning_penalty - missing_data_penalty
        
        return max(0.0, min(100.0, final_score))
    
    def get_validation_report(self, validation_result: ValidationResult) -> str:
        """
        Genera un reporte de validación en texto
        
        Args:
            validation_result: Resultado de la validación
            
        Returns:
            Reporte en formato texto
        """
        report = []
        report.append("=== REPORTE DE VALIDACIÓN DE FACTURA ===\n")
        
        # Estado general
        status = "✅ VÁLIDA" if validation_result.is_valid else "❌ INVÁLIDA"
        report.append(f"Estado: {status}")
        report.append(f"Score de validación: {validation_result.score:.1f}/100\n")
        
        # Errores
        if validation_result.errors:
            report.append("🚨 ERRORES ENCONTRADOS:")
            for i, error in enumerate(validation_result.errors, 1):
                report.append(f"  {i}. {error}")
            report.append("")
        
        # Warnings
        if validation_result.warnings:
            report.append("⚠️ ADVERTENCIAS:")
            for i, warning in enumerate(validation_result.warnings, 1):
                report.append(f"  {i}. {warning}")
            report.append("")
        
        # Detalles por categoría
        if validation_result.details:
            report.append("📋 DETALLES POR CATEGORÍA:")
            for category, details in validation_result.details.items():
                if details.get('errors') or details.get('warnings'):
                    report.append(f"\n{category.replace('_', ' ').title()}:")
                    if details.get('errors'):
                        for error in details['errors']:
                            report.append(f"  - Error: {error}")
                    if details.get('warnings'):
                        for warning in details['warnings']:
                            report.append(f"  - Warning: {warning}")
        
        return "\n".join(report)
