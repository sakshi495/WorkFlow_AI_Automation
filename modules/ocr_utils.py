import pytesseract
from PIL import Image
import tempfile
import os
import logging
from pdf2image import convert_from_path

logger = logging.getLogger(__name__)

def extract_text_from_image(image_path: str) -> str:
    """Extract text from an image file using Tesseract OCR."""
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
        return text.strip()
    except Exception as e:
        logger.error(f"Error extracting text from image {image_path}: {e}")
        return ""

def pdf_to_images_and_ocr(pdf_path: str) -> str:
    """
    Convert PDF pages to images and run OCR on each.
    Returns concatenated OCR text from all pages.
    """
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            images = convert_from_path(pdf_path, dpi=300, output_folder=temp_dir)
            logger.info(f"Converted PDF to {len(images)} image(s) for OCR fallback.")

            all_text = []
            for i, img in enumerate(images):
                temp_image_path = os.path.join(temp_dir, f"page_{i+1}.png")
                img.save(temp_image_path, "PNG")
                text = extract_text_from_image(temp_image_path)
                if text:
                    all_text.append(text)
            return "\n".join(all_text)
    except Exception as e:
        logger.error(f"Error converting PDF to images for OCR: {e}")
        return ""
