import os
from docx import Document
import pymysql as mysql


DOCX_FILE = "Divide and Rule_ A Strategy of Power, Control, and Consequence.docx"
OUTPUT_DIR = "eximg"

os.makedirs(OUTPUT_DIR, exist_ok=True)

doc = Document(DOCX_FILE)

def is_heading(paragraph):
    for run in paragraph.runs:
        if run.bold and run.font.size and run.font.size.pt > 10:
            return True
    return False

image_count = 0
image_records = []

content_para_idx = -1

for paragraph in doc.paragraphs:

    if is_heading(paragraph):
        continue

    content_para_idx += 1

    for run in paragraph.runs:
        drawing_elems = run._element.xpath(".//w:drawing")
        if not drawing_elems:
            continue

        for drawing in drawing_elems:
            blip = drawing.xpath(".//a:blip")
            if not blip:
                continue

            embed = blip[0].get(
                "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
            )
            image_part = doc.part.related_parts[embed]

            image_bytes = image_part.blob
            image_ext = image_part.content_type.split("/")[-1]

            image_count += 1
            image_name = f"image_{image_count}.{image_ext}"
            image_path = os.path.join(OUTPUT_DIR, image_name)

            with open(image_path, "wb") as f:
                f.write(image_bytes)

            image_records.append((content_para_idx, image_name))

print(f"Extracted {image_count} images with paragraph mapping")


conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    autocommit=True
)
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS doc_images;")

cur.execute("""
    CREATE TABLE doc_images (
        id INT AUTO_INCREMENT PRIMARY KEY,
        paragraph_index INT NOT NULL,
        image_name VARCHAR(255) NOT NULL
    );
""")

cur.executemany(
    "INSERT INTO doc_images (paragraph_index, image_name) VALUES (%s, %s);",
    image_records
)


cur.close()
conn.close()
