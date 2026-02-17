# Weak score calculations  2.8
import pymysql as mysql
import re

# Load Weak Words
WEAK_WORDS_FILE = "weak_words.txt"

with open(WEAK_WORDS_FILE, "r") as f:
    weak_words = [w.strip().lower() for w in f.readlines()]
weak_words_set = set(weak_words)  # faster lookup


# ----------------------------
# DB Connection
# ----------------------------
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()


truncate_sql = "TRUNCATE TABLE table11"
cur.execute(truncate_sql)

# ----------------------------
# Clean + tokenize helper
# ----------------------------
def tokenize(text):
    """Tokenize words; lower-case; remove punctuation."""
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)  # keep alphanumerics & spaces
    text = re.sub(r"\s+", " ", text).strip()
    return text.split()


# ----------------------------
# Compute weak_score for a sentence
# ----------------------------
def compute_weak_score(sentence):
    words = tokenize(sentence)

    if not words:
        return 0.0

    # --- Rule 1: If first word is a weak word → score = 2 ---
    if words[0] in weak_words_set:
        return 2.0

    # --- Rule 2: weak_score = (# weak words) / (total words) ---
    total_words = len(words)
    weak_count = sum(1 for w in words if w in weak_words_set)

    return weak_count / total_words if total_words > 0 else 0.0


# ----------------------------
# Fetch all sentences from table1
# ----------------------------
cur.execute("SELECT id, sentence FROM table1 ORDER BY id ASC;")
rows = cur.fetchall()

print(f"Loaded {len(rows)} sentences from table1")


# ----------------------------
# Insert weak scores
# ----------------------------
insert_sql = "INSERT INTO table11 (id, weak_score) VALUES (%s, %s)"

count = 0

for row in rows:
    sid, sentence = row
    score = round(compute_weak_score(sentence), 4)
    cur.execute(insert_sql, (sid, score))
    count += 1

conn.commit()

print(f"Inserted {count} weak scores into table11.")

cur.close()
conn.close()
