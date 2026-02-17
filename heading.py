import pymysql as mysql
from docx import Document

# DB connection
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()


HEADING_FONT_THRESHOLD_PT = 12.0


def run_is_bold(run):
    return bool(run.bold)


def run_font_size_pt(run):
    if run.font and run.font.size:
        try:
            return float(run.font.size.pt)
        except:
            return 0.0
    return 0.0


def paragraph_is_heading(para):
    max_size_on_bold = 0.0
    for run in para.runs:
        if run_is_bold(run):
            size = run_font_size_pt(run)
            max_size_on_bold = max(max_size_on_bold, size)
    return max_size_on_bold >= HEADING_FONT_THRESHOLD_PT

def paragraph_is_in_table(para):
    parent = para._p
    while parent is not None:
        if parent.tag.endswith('}tc'):
            return True
        parent = parent.getparent()
    return False

def paragraph_is_bold_small(para, threshold_pt=12.0):
    """
    Returns True if ALL non-empty runs are bold
    AND max font size is below threshold
    """
    max_size = 0.0
    has_text = False

    for run in para.runs:
        text = run.text.strip()
        if not text:
            continue

        has_text = True

        if not run_is_bold(run):
            return False   # mixed formatting → real content

        size = run_font_size_pt(run)
        max_size = max(max_size, size)

    if not has_text:
        return False

    return max_size < threshold_pt



def extract_headings(docx_path):

    truncate_sql = "TRUNCATE TABLE table_heading"
    

    cur.execute(truncate_sql)
    conn.commit()
    doc = Document(docx_path)

    # First pass: identify headings + content paragraphs
    info = []   # { "text", "is_heading" }

    for para in doc.paragraphs:
        # SKIP table paragraphs
        if paragraph_is_in_table(para):
            info.append({"text": "", "is_heading": False})
            continue

        text = para.text.strip()
        if not text:
            info.append({"text": "", "is_heading": False})
            continue


        # Detect heading
        is_h = paragraph_is_heading(para)

        # Detect bold-small junk paragraph
        is_bold_small = paragraph_is_bold_small(para, HEADING_FONT_THRESHOLD_PT)

        # Decide inclusion
        if is_bold_small:
            info.append({"text": "", "is_heading": False})
        else:
            info.append({"text": text, "is_heading": is_h})


    # Second pass: assign para_no only to NON-HEADING text paragraphs
    para_no = 0
    actual_para_number = []  # stores para_no or None

    for p in info:
        if p["text"] and not p["is_heading"]:
            para_no += 1
            actual_para_number.append(para_no)
        else:
            actual_para_number.append(None)

    # Third pass: for each heading, find the next non-heading para_no
    for i, p in enumerate(info):
        if not p["is_heading"]:
            continue

        heading_text = p["text"]

        target_no = None
        for j in range(i + 1, len(info)):
            if actual_para_number[j] is not None:
                target_no = actual_para_number[j]
                break

        # If no next content paragraph exists → fallback but rare
        if target_no is None:
            target_no = para_no

        cur.execute(
            "INSERT INTO table_heading (heading, parano) VALUES (%s, %s)",
            (heading_text, target_no)
        )

    print("Headings inserted.")


# Run
extract_headings("Divide and Rule_ A Strategy of Power, Control, and Consequence.docx")
