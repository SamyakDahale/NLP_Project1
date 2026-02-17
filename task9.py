# TFscore    2.9 Tf-IDF (Term Frequency component only)
# This module computes a TF-based score for each sentence
# based on word frequency across the entire document.

import pymysql as mysql
import re
import math
import nltk
from nltk.corpus import stopwords

# Download stopword list
nltk.download('stopwords')

# Load English stopwords
stop_words = set(stopwords.words("english"))

# -----------------------
# DB Connection
# -----------------------
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cursor = conn.cursor()

# Clear previous TF scores
truncate_sql = "TRUNCATE TABLE table9"
cursor.execute(truncate_sql)

# -----------------------
# Text Cleaning & Tokenization
# Lowercase, remove punctuation, remove stopwords
# -----------------------
def clean_and_tokenize(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = [t for t in text.split() if t not in stop_words]
    return tokens

# -----------------------
# Load sentences from document
# -----------------------
cursor.execute("SELECT id, sentence FROM table1 ORDER BY id")
rows = cursor.fetchall()

sentence_tokens = {}   # tokens per sentence
all_tokens = []        # tokens across entire document

for row in rows:
    sid, sentence = row
    tokens = clean_and_tokenize(sentence)
    sentence_tokens[sid] = tokens
    all_tokens.extend(tokens)

# -----------------------
# Global document statistics
# -----------------------
total_words = len(all_tokens)

# Frequency of each word across entire document
word_freq = {}
for w in all_tokens:
    word_freq[w] = word_freq.get(w, 0) + 1

# -----------------------
# Term Frequency (TF) computation
# TF is document-level, not sentence-level
# -----------------------
def TF(word):
    """
    TF(word) = sqrt( (count(word) * 100) / total_words )
    """
    count = word_freq.get(word, 0)
    return math.sqrt((count * 100) / total_words) if total_words > 0 else 0

# -----------------------
# Compute TF score per sentence
# -----------------------
insert_sql = "REPLACE INTO table9 (id, TFScore) VALUES (%s, %s)"

for sid, tokens in sentence_tokens.items():
    # Sentence score is the sum of TF values of its words
    score = round(sum(TF(w) for w in tokens), 4)
    cursor.execute(insert_sql, (sid, score))

conn.commit()
cursor.close()
conn.close()

print("TF scores successfully stored in table9.")
