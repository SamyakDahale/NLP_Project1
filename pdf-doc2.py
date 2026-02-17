import pdfplumber
from docx import Document
import os

# Hardcoded file names
pdf_file = "1. Artificial Intelligence.pdf"
docx_file = "1. Artificial Intelligence123.docx"

# Get current script directory
base_dir = os.path.dirname(os.path.abspath(__file__))

pdf_path = os.path.join(base_dir, pdf_file)
docx_path = os.path.join(base_dir, docx_file)

# Read PDF and extract text
doc = Document()

with pdfplumber.open(pdf_path) as pdf:
    for page in pdf.pages:
        text = page.extract_text()
        if text.strip():  # Add text to the DOCX file if not empty
            doc.add_paragraph(text)

# Save the DOCX file
doc.save(docx_path)

print(f"Conversion complete: {docx_path}")