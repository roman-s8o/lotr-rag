import os
import logging
from PyPDF2 import PdfReader

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PDF_FILENAME = "lotr_trilogy.pdf"

def load_pdf_text(data_dir: str) -> str:
    pdf_path = os.path.join(data_dir, PDF_FILENAME)
    
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at {pdf_path}. Please add lotr_trilogy.pdf to the data/ directory.")
    
    logger.info(f"Loading PDF from {pdf_path}...")
    
    reader = PdfReader(pdf_path)
    full_text = ""
    
    for page_num, page in enumerate(reader.pages):
        text = page.extract_text()
        full_text += text + "\n"
    
    logger.info(f"PDF loaded successfully. Total pages: {len(reader.pages)}")
    
    return full_text

def download_data(data_dir: str) -> str:
    return load_pdf_text(data_dir)
