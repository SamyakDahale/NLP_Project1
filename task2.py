# Unchanged, have updated the logic, so this is wrong

import pymysql as mysql
from docx import Document
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import re
import ssl
import pickle

# Ensure NLTK resources are available
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

nltk.download('stopwords', quiet=True)

# Load tokenizer (custom path same as your setup)
tokenizer_path = '/home/samyak-dahalelinux/nltk_data/tokenizers/punkt/english.pickle'
with open(tokenizer_path, 'rb') as f:
    tokenizer = pickle.load(f)

# Config
DOCX_PATH = "2. Coral Reefs and Marine Biodiversity (1).docx"  # Path to your DOCX file
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

# Initialize stemmer and stopwords
stemmer = PorterStemmer()
stop_words = set(stopwords.words('english'))

def preprocess_sentence(text):
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    tokens = text.split()
    tokens = [t for t in tokens if t not in stop_words]
    return " ".join(tokens)

def split_sentences(text):
    """Use custom tokenizer to split sentences"""
    return [s.strip() for s in tokenizer.tokenize(text) if s.strip()]

# Main insert logic
def insert_processed_sentences(docx_path):
    doc = Document(docx_path)

    insert_sql = """
    INSERT INTO table2 (`Index`, Sentence)
    VALUES (%s, %s)
    """

    sentence_id = 1

    for para in doc.paragraphs:
        sentences = split_sentences(para.text)
        for sentence in sentences:
            processed = preprocess_sentence(sentence)
            Index = f"S{sentence_id}"
            cur.execute(insert_sql, (Index, processed))
            sentence_id += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"Inserted {sentence_id - 1} processed sentences into table1.")

# Run
if __name__ == "__main__":
    insert_processed_sentences(DOCX_PATH)
