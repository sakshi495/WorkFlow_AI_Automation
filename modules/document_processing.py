import logging
import pandas as pd
from pathlib import Path
from typing import Dict, Any

from final_table_ex import (
    extract_table_with_groq_safe,
    extract_table_with_regex,
    extract_table_with_gemini
)
from modules.ocr_utils import extract_text_from_image, pdf_to_images_and_ocr
from modules.pdf_utils import (
    process_pdf_with_pypdf2,
    process_pdf_with_pdfplumber
)

logger = logging.getLogger(__name__)

def process_document(file_path: str) -> Dict[str, Any]:
    """
    Process a document (PDF/Image) and extract tables with multi-level fallbacks:
    1. Regex
    2. Groq (chunked)
    3. Gemini
    4. PDF-to-image OCR → Groq
    """
    file_path = Path(file_path)
    if not file_path.exists():
        return {
            "success": False,
            "error": f"File not found: {file_path}",
            "tables": [],
            "table_count": 0,
            "text": "",
            "has_tables": False,
            "extraction_method": "none",
            "method": "file_not_found"
        }

    file_ext = file_path.suffix.lower()
    extracted_text = ""
    df = pd.DataFrame()

    try:
        # Step 1: Extract text
        if file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
            extracted_text = extract_text_from_image(str(file_path))

        elif file_ext == '.pdf':
            # Try PyPDF2 first
            extracted_text = process_pdf_with_pypdf2(str(file_path))
            if not extracted_text:
                extracted_text = process_pdf_with_pdfplumber(str(file_path))
            # Save extracted text to extracted_text folder
            extracted_text_dir = Path("extracted_text_uploads")
            extracted_text_dir.mkdir(exist_ok=True)
            txt_filename = extracted_text_dir / (file_path.stem + ".txt")
            with open(txt_filename, "w", encoding="utf-8") as f:
                f.write(extracted_text or "")

        has_tables = False
        extraction_method = 'none'

        # Step 2: Regex
        if extracted_text:
            df = extract_table_with_regex(extracted_text)
            if not df.empty:
                has_tables = True
                extraction_method = 'regex'

        # Step 3: Groq (safe)
        if df.empty and extracted_text:
            df = extract_table_with_groq_safe(extracted_text, str(file_path))
            if not df.empty:
                has_tables = True
                extraction_method = 'groq'

        # Step 4: Gemini
        if df.empty and extracted_text:
            df = extract_table_with_gemini(extracted_text)
            if not df.empty:
                has_tables = True
                extraction_method = 'gemini'

        # Step 5: PDF-to-image OCR fallback
        if df.empty and file_ext == ".pdf":
            logger.info("Falling back to PDF-to-image OCR...")
            ocr_text = pdf_to_images_and_ocr(str(file_path))
            if ocr_text:
                df = extract_table_with_groq_safe(ocr_text, str(file_path))
                if not df.empty:
                    has_tables = True
                    extraction_method = 'pdf_image_ocr_groq'

        return {
            "success": has_tables,
            "error": None if has_tables else "No table extracted",
            "tables": [df] if has_tables else [],
            "table_count": len(df) if has_tables else 0,
            "text": extracted_text,
            "has_tables": has_tables,
            "extraction_method": extraction_method,
            "method": "image" if file_ext != ".pdf" else "pdf"
        }

    except Exception as e:
        logger.error(f"Error processing document: {e}")
        return {
            "success": False,
            "error": str(e),
            "tables": [],
            "table_count": 0,
            "text": extracted_text,
            "has_tables": False,
            "extraction_method": "none",
            "method": "error"
        }
