"""
Módulo para procesamiento de OCR (Reconocimiento Óptico de Caracteres)
Extrae texto de imágenes de facturas usando Tesseract
"""

import cv2
import numpy as np
from PIL import Image
import pytesseract
import re
from typing import List, Tuple, Optional


class OCRProcessor:
    """Procesador de OCR para extraer texto de imágenes de facturas"""
    
    def __init__(self):
        """Inicializa el procesador OCR"""
        # Configurar ruta de Tesseract si no está en PATH
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Configuración para español
        self.tesseract_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,€$%-+()[]{}:; '
        
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocesa la imagen para mejorar la calidad del OCR
        
        Args:
            image_path: Ruta de la imagen
            
        Returns:
            Imagen preprocesada como array de numpy
        """
        # Cargar imagen
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"No se pudo cargar la imagen: {image_path}")
        
        # Convertir a escala de grises
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Aplicar filtro bilateral para reducir ruido
        denoised = cv2.bilateralFilter(gray, 9, 75, 75)
        
        # Aplicar umbralización adaptativa
        thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Morfología para limpiar la imagen
        kernel = np.ones((1, 1), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    def extract_text(self, image_path: str, preprocess: bool = True) -> str:
        """
        Extrae texto de una imagen usando OCR
        
        Args:
            image_path: Ruta de la imagen
            preprocess: Si aplicar preprocesamiento
            
        Returns:
            Texto extraído de la imagen
        """
        try:
            if preprocess:
                # Usar imagen preprocesada
                processed_image = self.preprocess_image(image_path)
                # Convertir de OpenCV a PIL
                pil_image = Image.fromarray(processed_image)
            else:
                # Usar imagen original
                pil_image = Image.open(image_path)
            
            # Extraer texto con Tesseract
            text = pytesseract.image_to_string(
                pil_image, 
                config=self.tesseract_config,
                lang='eng'  # Inglés (disponible por defecto)
            )
            
            return text.strip()
            
        except Exception as e:
            raise Exception(f"Error en OCR: {str(e)}")
    
    def extract_text_with_confidence(self, image_path: str) -> List[Tuple[str, float]]:
        """
        Extrae texto con información de confianza
        
        Args:
            image_path: Ruta de la imagen
            
        Returns:
            Lista de tuplas (texto, confianza)
        """
        try:
            # Cargar imagen
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"No se pudo cargar la imagen: {image_path}")
            
            # Obtener datos de OCR con confianza
            data = pytesseract.image_to_data(
                image, 
                config=self.tesseract_config,
                lang='eng',
                output_type=pytesseract.Output.DICT
            )
            
            # Procesar resultados
            results = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                text = data['text'][i].strip()
                confidence = float(data['conf'][i])
                
                if text and confidence > 30:  # Filtrar texto con baja confianza
                    results.append((text, confidence))
            
            return results
            
        except Exception as e:
            raise Exception(f"Error en OCR con confianza: {str(e)}")
    
    def find_numbers_in_text(self, text: str) -> List[Tuple[str, float]]:
        """
        Encuentra todos los números en el texto extraído
        
        Args:
            text: Texto extraído
            
        Returns:
            Lista de tuplas (número, posición en texto)
        """
        # Patrones para diferentes formatos de números
        patterns = [
            r'\d+[.,]\d{2}',  # 123.45 o 123,45
            r'\d+[.,]\d+',    # 123.4 o 123,4
            r'\d+',           # 123
            r'€\s*\d+[.,]\d{2}',  # € 123.45
            r'\$\s*\d+[.,]\d{2}', # $ 123.45
        ]
        
        numbers = []
        for pattern in patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                number_text = match.group()
                # Limpiar el número
                clean_number = re.sub(r'[€$\s]', '', number_text)
                clean_number = clean_number.replace(',', '.')
                
                try:
                    number_value = float(clean_number)
                    numbers.append((number_text, number_value))
                except ValueError:
                    continue
        
        return numbers
    
    def get_text_lines(self, text: str) -> List[str]:
        """
        Divide el texto en líneas y las limpia
        
        Args:
            text: Texto completo
            
        Returns:
            Lista de líneas limpias
        """
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            cleaned = line.strip()
            if cleaned and len(cleaned) > 2:  # Filtrar líneas muy cortas
                cleaned_lines.append(cleaned)
        
        return cleaned_lines
