# insura_frontend/pdf_utils.py
import fitz
from pdf2image import convert_from_path
import pytesseract
from PIL import Image, ImageFilter, ImageOps
import numpy as np
import os

# Try to import Google Cloud Document AI (optional enhancement)
try:
    from google.cloud import documentai_v1
    DOCUMENT_AI_AVAILABLE = True
except ImportError:
    DOCUMENT_AI_AVAILABLE = False
    print("Google Cloud Document AI not available, using fallback OCR")

# Google Cloud Document AI Configuration (only used if available)
PROJECT_ID = "animated-scope-465510-u9"
LOCATION = "us"
PROCESSOR_ID = "b9763a342534180f"
CREDENTIALS_PATH = r"C:\Users\Theja\Downloads\animated-scope-465510-u9-5ce0d5e48365.json"

def extract_text_with_documentai(pdf_path: str) -> str:
    """Extract text using Google Cloud Document AI for better accuracy"""
    if not DOCUMENT_AI_AVAILABLE:
        return None
    
    try:
        # Set up the Document AI client
        client = documentai_v1.DocumentProcessorServiceClient()
        
        # Read the PDF file
        with open(pdf_path, "rb") as f:
            pdf_content = f.read()
        
        # Configure the process request
        name = f"projects/{PROJECT_ID}/locations/{LOCATION}/processors/{PROCESSOR_ID}"
        raw_document = documentai_v1.RawDocument(content=pdf_content, mime_type="application/pdf")
        
        # Process the document
        request = documentai_v1.ProcessRequest(name=name, raw_document=raw_document)
        result = client.process_document(request=request)
        document = result.document
        
        # Extract text from the document
        text = document.text
        
        # Extract tables if present - FIXED: Properly handle table structure
        table_text = ""
        for page in document.pages:
            if hasattr(page, 'tables') and page.tables:
                for table in page.tables:
                    table_text += "\n=== TABLE ===\n"
                    # Handle header rows
                    if hasattr(table, 'header_rows') and table.header_rows:
                        for row in table.header_rows:
                            if hasattr(row, 'cells'):
                                try:
                                    row_text = " | ".join([cell.layout.text for cell in row.cells if hasattr(cell, 'layout') and hasattr(cell.layout, 'text')])
                                    table_text += row_text + "\n"
                                except Exception as e:
                                    # Skip problematic cells
                                    continue
                    # Handle body rows
                    if hasattr(table, 'body_rows') and table.body_rows:
                        for row in table.body_rows:
                            if hasattr(row, 'cells'):
                                try:
                                    row_text = " | ".join([cell.layout.text for cell in row.cells if hasattr(cell, 'layout') and hasattr(cell.layout, 'text')])
                                    table_text += row_text + "\n"
                                except Exception as e:
                                    # Skip problematic cells
                                    continue
                    table_text += "=== END TABLE ===\n"
        
        return text + table_text
        
    except Exception as e:
        # Only log critical errors, not layout issues
        if "Unknown field for Layout" not in str(e):
            print(f"Document AI Error: {e}")
        return None

def preprocess_image(image):
    """Preprocess image for better OCR results"""
    # Convert to grayscale
    image = image.convert('L')
    # Increase contrast
    image = ImageOps.autocontrast(image)
    # Apply thresholding
    image = image.point(lambda x: 0 if x < 160 else 255, '1')
    # Denoise (optional, can use median filter)
    image = image.filter(ImageFilter.MedianFilter(size=3))
    return image

def extract_text_from_pdf(pdf_path: str) -> str:
    """Main function to extract text from PDF - preserves original working logic"""
    text = ""
    
    # Try Google Cloud Document AI first (if available and credentials exist)
    if DOCUMENT_AI_AVAILABLE and os.path.exists(CREDENTIALS_PATH):
        try:
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = CREDENTIALS_PATH
            docai_text = extract_text_with_documentai(pdf_path)
            if docai_text and len(docai_text.strip()) > 100:  # Only use if we got substantial text
                print("Using Google Cloud Document AI for extraction")
                return docai_text
        except Exception as e:
            print(f"Document AI failed, using fallback: {e}")
    
    # Original working logic (preserved) - IMPROVED with better OCR
    try:
        with fitz.open(pdf_path) as doc:
            for page in doc:
                page_text = page.get_text()
                text += page_text
        
        # Always run OCR for better accuracy, not just when text is short
        images = convert_from_path(pdf_path, dpi=300)
        for image in images:
            preprocessed = preprocess_image(image)
            # Use Tesseract config for better accuracy
            custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,()-/: '
            ocr_text = pytesseract.image_to_string(preprocessed, config=custom_config, lang='eng')
            text += '\n' + ocr_text
    except Exception as e:
        text += f"\n[OCR ERROR: {e}]"
    
    return text