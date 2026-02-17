from pdf2docx import Converter
import os

# Hardcoded file names
pdf_file = "1. Artificial Intelligence.pdf"
docx_file = "1. Artificial Intelligence123.docx"

# Get current script directory
base_dir = os.path.dirname(os.path.abspath(__file__))

pdf_path = os.path.join(base_dir, pdf_file)
docx_path = os.path.join(base_dir, docx_file)

# Convert PDF to DOCX
converter = Converter(pdf_path)
converter.convert(docx_path, start=0, end=None)
converter.close()

print(f"Conversion complete: {docx_path}")
