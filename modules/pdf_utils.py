import logging
from llama_index.core import SimpleDirectoryReader
import pdfplumber
import PyPDF2
import os
import tempfile

logger = logging.getLogger(__name__)

def extract_text_llama_index(pdf_path: str) -> str:
    """
    Extract text using LlamaIndex SimpleDirectoryReader.
    Falls back to empty string if LlamaIndex not available.
    """
    try:
        docs = SimpleDirectoryReader(input_files=[pdf_path]).load_data()
        return "\n".join(doc.text for doc in docs if doc.text)
    except ImportError:
        logger.warning("LlamaIndex not installed — skipping LlamaIndex extraction.")
        return ""
    except Exception as e:
        logger.error(f"Error extracting with LlamaIndex: {e}")
        return ""

def process_pdf_with_pypdf2(pdf_path: str) -> str:
    """Extract text from PDF using PyPDF2."""
    try:
        text = ""
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        logger.error(f"Error extracting text with PyPDF2: {e}")
        return ""

def process_pdf_with_pdfplumber(pdf_path: str) -> str:
    """Extract text from PDF using pdfplumber."""
    try:
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        logger.error(f"Error extracting text with pdfplumber: {e}")
        return ""
