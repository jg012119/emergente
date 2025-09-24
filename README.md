# Validador de Facturas con OCR

Una aplicación en Python para validar facturas a partir de imágenes, verificando:
- Importe total correcto
- Cálculo de impuestos (con o sin IVA)
- Validación de numeración
- Sin uso de APIs externas

## Requisitos

- Python 3.11.9
- Tesseract OCR instalado en el sistema

## Instalación

### Método Automático (Recomendado)
```bash
python setup.py
```

### Método Manual

1. Instalar Tesseract OCR:
   - **Windows**: Descargar desde https://github.com/UB-Mannheim/tesseract/wiki
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr tesseract-ocr-spa`

2. Instalar dependencias de Python:
```bash
pip install -r requirements.txt
```

## Uso

### Interfaz Gráfica (Recomendado)
```bash
python main.py
```

### Modo de Prueba (Línea de Comandos)
```bash
python test_example.py
```

## Funcionalidades

- **OCR**: Extrae texto de imágenes de facturas
- **Parser inteligente**: Identifica importes, impuestos y numeración
- **Validación**: Verifica cálculos matemáticos
- **Interfaz gráfica**: Fácil de usar con drag & drop
- **Sin APIs externas**: Todo funciona localmente

## Estructura del Proyecto

```
├── main.py              # Aplicación principal
├── gui.py              # Interfaz gráfica
├── ocr_processor.py     # Módulo de OCR
├── invoice_parser.py    # Parser de facturas
├── validator.py         # Lógica de validación
├── test_example.py      # Script de prueba
├── setup.py            # Configuración automática
├── requirements.txt     # Dependencias
└── README.md           # Documentación
```

## Características Técnicas

- **OCR**: Tesseract con preprocesamiento de imagen
- **Idioma**: Optimizado para español
- **Validación**: Cálculos matemáticos, coherencia y formato
- **Interfaz**: Tkinter con vista previa de imagen
- **Sin APIs**: Todo funciona localmente
