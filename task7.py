#Strong Words   2.6
import pymysql as mysql
import re

# 
# Load strong words list
with open("strong_words.txt", "r", encoding="utf-8") as f:
    STRONG_WORDS = set(w.strip().lower() for w in f if w.strip())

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

truncate_sql = "TRUNCATE TABLE table7"
cursor.execute(truncate_sql)

cursor.execute("SELECT id, sentence FROM table1 ORDER BY id")
rows = cursor.fetchall()

# -----------------------
# Count strong words per document
# -----------------------
doc_strong_count = 0
sentences_tokens = {}

for row_id, sentence in rows:
    tokens = re.findall(r'\b\w+\b', sentence.lower())
    sentences_tokens[row_id] = tokens
    doc_strong_count += sum(1 for t in tokens if t in STRONG_WORDS)

# avoid divide-by-zero
if doc_strong_count == 0:
    doc_strong_count = 1



# Clear table for fresh run
cursor.execute("DELETE FROM table7")

# -----------------------
# Insert strong_score per sentence
# -----------------------
count =0
for row_id, tokens in sentences_tokens.items():
    strong_count = sum(1 for t in tokens if t in STRONG_WORDS)
    strong_score = round(strong_count / doc_strong_count, 4)

    cursor.execute(
        "INSERT INTO table7 (id, strongscore) VALUES (%s, %s)",
        (row_id, strong_score),
    )
    count +=1

conn.commit()
conn.close()

print(f"table7 created successfully with {count} entries.")
