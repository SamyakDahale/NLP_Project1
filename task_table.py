from docx import Document
import pandas as pd
import os
from docx.shared import Pt

def get_all_headings_with_fontsize_11(doc):
    """
    Find all paragraph texts where the font size is exactly 11 pt.
    These will be treated as table headings.
    """
    headings = []
    for para in doc.paragraphs:
        # skip blank paragraphs
        if not para.text.strip():
            continue
        
        # check font size for all runs
        is_size_11 = True
        for run in para.runs:
            if run.font.size is None or run.font.size != Pt(11):
                is_size_11 = False
                break

        if is_size_11:
            headings.append(para.text.strip())

    return headings


def extract_tables_from_docx(docx_path, output_folder="ex_tables"):

    os.makedirs(output_folder, exist_ok=True)
    doc = Document(docx_path)

    # extract all font-size=11 headings
    headings = get_all_headings_with_fontsize_11(doc)

    table_count = 0
    heading_index = 0

    for table_index, table in enumerate(doc.tables, start=1):

        if heading_index < len(headings):
            heading = headings[heading_index]
            heading_index += 1
        else:
            heading = None

        # sanitize filename
        if heading:
            safe_name = "".join(c for c in heading if c.isalnum() or c in (' ', '_')).strip()
            base_name = safe_name
        else:
            base_name = f"table_{table_index}"  # default filename


        # extract table rows
        rows = []
        for row in table.rows:
            rows.append([cell.text.strip() for cell in row.cells])

        df = pd.DataFrame(rows)

        csv_path = os.path.join(output_folder, f"{base_name}.csv")
        xlsx_path = os.path.join(output_folder, f"{base_name}.xlsx")

        df.to_csv(csv_path, index=False, encoding="utf-8")
        df.to_excel(xlsx_path, index=False)

        print(f"Extracted table {table_index} → {csv_path}")

        table_count += 1

    print(f"Extracted {table_count} tables.")
    

# Run
docx_path = "Divide and Rule_ A Strategy of Power, Control, and Consequence.docx"
extract_tables_from_docx(docx_path, output_folder="ex_tables")