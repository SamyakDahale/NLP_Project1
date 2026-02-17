#  create ppt
#
from pptx.enum.text import MSO_AUTO_SIZE

import pymysql as mysql
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
import os
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN 


# -------------------------------------------
# MYSQL CONNECTION
# -------------------------------------------
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
df_head = pd.read_sql(
    "SELECT * FROM table_heading ORDER BY parano, srno", conn
)


df_head_sorted = df_head.sort_values(["parano", "srno"])
first_heading_row = df_head_sorted.iloc[0]
first_heading_text = first_heading_row["heading"]
first_heading_parano = int(first_heading_row["parano"])

df_sent = pd.read_sql(
    "SELECT * FROM table_summary_level2 ORDER BY parano, ParagraphSentenceId", conn
)

df_sent = pd.read_sql(
    "SELECT * FROM table_summary_level2 ORDER BY parano, ParagraphSentenceId", conn
)

# ==============================
# LOAD IMAGE MAPPING (ADD HERE)
# ==============================
df_img = pd.read_sql(
    "SELECT paragraph_index AS parano, image_name FROM doc_images ORDER BY id",
    conn
)

from collections import defaultdict
img_map = defaultdict(list)

for _, row in df_img.iterrows():
    img_map[int(row["parano"])].append(row["image_name"])


df_head["parano"] = df_head["parano"].astype(int)
df_sent["parano"] = df_sent["parano"].astype(int)

paras = (
    pd.concat([
        df_head[["parano"]],
        df_sent[["parano"]]
    ])
    .drop_duplicates()
    .sort_values("parano")
    ["parano"]
    .tolist()
)

# ------------------------------
# INCLUDE IMAGE-ONLY PARAGRAPHS
# ------------------------------
image_paras = df_img["parano"].astype(int).unique().tolist()

paras = sorted(set(paras) | set(image_paras))


# -------------------------------------------
# CREATE PRESENTATION
# -------------------------------------------
prs = Presentation()

layout_title_body = prs.slide_layouts[1]   # Title + Content
layout_title_only = prs.slide_layouts[5]   # Title only
blank_layout = prs.slide_layouts[6]


# -------------------------------------------
# FIRST SLIDE – SINGLE MAIN HEADING
# -------------------------------------------
slide = prs.slides.add_slide(blank_layout)

# Add a textbox for the title
textbox = slide.shapes.add_textbox(
    Inches(1.0),   # left
    Inches(2.5),   # top (adjusted for centering)
    Inches(8.0),   # width
    Inches(3.0)    # height (adjusted for centering)
)

text_frame = textbox.text_frame
text_frame.clear()  # Clear any default content
text_frame.word_wrap = True

# Add the title text
p = text_frame.add_paragraph()
p.text = first_heading_text
p.font.size = Pt(40)           # LARGE FONT
p.font.bold = True
p.font.name = "Calibri"
p.alignment = PP_ALIGN.CENTER
p.font.color.rgb = RGBColor(112, 48, 160)  # PURPLE
p.font.italic = False

# -------------------------------------------
# PROCESS PARAGRAPHS
# -------------------------------------------
for p in paras:

    # ==============================
    # LOAD SENTENCES ONCE
    # ==============================
    sent_df = df_sent[df_sent["parano"] == p]
    sentences = sent_df["sentence"].tolist()

    

    # ==============================
    # HEADING + FIRST SENTENCE
    # ==============================
    head_df = df_head[df_head["parano"] == p]
    head_df = head_df[head_df["heading"] != first_heading_text]

    if not head_df.empty and sentences:
        slide = prs.slides.add_slide(layout_title_only)

        # ---- HEADING ----
        title = slide.shapes.title
        title.text_frame.clear()

        title_para = title.text_frame.paragraphs[0]
        title_para.text = head_df.iloc[0]["heading"]
        title_para.font.size = Pt(38)
        title_para.font.bold = True
        title_para.font.name = "Calibri"
        title_para.font.color.rgb = RGBColor(192, 0, 0)

        # ---- FIRST SENTENCE ----
        textbox = slide.shapes.add_textbox(
            Inches(1.0),   # left
            Inches(3.2),   # top  (moved down)
            Inches(8.0),   # width
            Inches(1.6)    # height (reduced)
        )

        tf = textbox.text_frame
        tf.clear()
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE


        p1 = tf.paragraphs[0]
        p1.text = "• " + sentences[0]
        p1.font.size = Pt(28)
        p1.font.name = "Times New Roman"

        # REMOVE FIRST SENTENCE PERMANENTLY
        sentences = sentences[1:]

    # ==============================
    # SENTENCE SLIDES (2 PER SLIDE)
    # ==============================
    for i in range(0, len(sentences), 2):
        slide = prs.slides.add_slide(blank_layout)

        textbox = slide.shapes.add_textbox(
            Inches(1.0), Inches(1.8), Inches(8.0), Inches(3.5)
        )

        tf = textbox.text_frame
        tf.clear()
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE

        para1 = tf.paragraphs[0]
        para1.text = "• " + sentences[i]
        para1.font.size = Pt(28)
        para1.font.name = "Times New Roman"

        # spacer line
        spacer = tf.add_paragraph()
        spacer.text = ""
        spacer.font.size = Pt(14)

        if i + 1 < len(sentences):
            para2 = tf.add_paragraph()
            para2.text = "• " + sentences[i + 1]
            para2.font.size = Pt(28)
            para2.font.name = "Times New Roman"


    # ==============================
    # ADD IMAGES AFTER PARAGRAPH
    # ==============================
    if p in img_map:
        for img in img_map[p]:
            slide = prs.slides.add_slide(layout_title_only)
            slide.shapes.title.text = "Image"

            slide.shapes.add_picture(
                os.path.join("eximg", img),
                Inches(0.5),
                Inches(1.5),
                height=Inches(5)
            )



# -------------------------------------------
# ADD TABLES AT END
# -------------------------------------------
TABLE_FOLDER = "ex_tables"
if os.path.exists(TABLE_FOLDER):
    for f in sorted(os.listdir(TABLE_FOLDER)):
        if not f.lower().endswith(".csv"):
            continue
        if f.startswith("."):
            continue

        table_file = os.path.join(TABLE_FOLDER, f)

        slide = prs.slides.add_slide(layout_title_only)
        slide.shapes.title.text = os.path.splitext(f)[0]

        df_table = pd.read_csv(table_file)
        rows, cols = df_table.shape

        table_shape = slide.shapes.add_table(
            rows + 1, cols, Inches(0.3), Inches(1.5), Inches(9), Inches(5)
        )
        table = table_shape.table

        for c in range(cols):
            table.cell(0, c).text = str(df_table.columns[c])

        for r in range(rows):
            for c in range(cols):
                table.cell(r + 1, c).text = str(df_table.iloc[r, c])

        for cell in table.iter_cells():
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(14)

# -------------------------------------------
# SAVE PRESENTATION
# -------------------------------------------
OUTPUT = "Divide and Rule_ A Strategy of Power, Control, and Consequence 2.pptx"

prs.save(OUTPUT)

print("PPT created successfully:", OUTPUT)