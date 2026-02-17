import pymysql as mysql
from docx import Document
import nltk
import re
import ssl
import pickle

# Load tokenizer from custom path
tokenizer_path = '/home/samyak-dahalelinux/nltk_data/tokenizers/punkt/english.pickle'
with open(tokenizer_path, 'rb') as f:
    tokenizer = pickle.load(f)

# Config
DOCX_PATH = "Divide and Rule_ A Strategy of Power, Control, and Consequence.docx"  # Path to your DOCX file
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",  
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

# Clean text
def clean(text):
    return re.sub(r"\s+", " ", text.strip())

# Use custom tokenizer instead of nltk.sent_tokenize()
def split_sentences(text):
    return [clean(s) for s in tokenizer.tokenize(text) if clean(s)]

def get_max_font_size(para):
    max_size = 0
    for run in para.runs:
        if run.font.size:
            try:
                size_pt = run.font.size.pt
            except:
                size_pt = 0
            max_size = max(max_size, size_pt)
    return max_size

def is_paragraph_bold(para):
    """Check if any run in the paragraph is bold."""
    for run in para.runs:
        if run.bold:  # If any run is bold, return True
            return True
    return False

# Main insert logic
def insert_sentences_to_db(docx_path):
    doc = Document(docx_path)

    truncate_sql = "TRUNCATE TABLE table1"
    cur.execute(truncate_sql)
    conn.commit()  

    insert_sql = """
        INSERT INTO table1 (sentence, parano, ParagraphSentenceId)
        VALUES (%s, %s, %s)
    """
    

    parano = 0              # counts only paragraphs that are NOT ignored
    sentence_global_id = 1  # optional if needed later

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue

        # CHECK FONT SIZE OF PARAGRAPH
        max_font_size = get_max_font_size(para)

        # IGNORE PARAGRAPHS whose font > 12 or are bold
        if max_font_size > 12 or is_paragraph_bold(para):
            continue

        # This paragraph is valid → increment parano
        parano += 1

        # split into sentences
        sentences = split_sentences(text)

        # store sentences with local index
        for para_sent_idx, sentence in enumerate(sentences, start=1):
            cur.execute(insert_sql, (sentence, parano, para_sent_idx))
            sentence_global_id += 1

    conn.commit()
    cur.close()
    conn.close()

    print(f"{parano} Inserted sentences into table1 with font filtering applied.")



# Run
if __name__ == "__main__":
    insert_sentences_to_db(DOCX_PATH)
