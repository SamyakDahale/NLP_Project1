#   Title similarity score   2.3
import pymysql as mysql
import nltk
import re
import sys

nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("averaged_perceptron_tagger", quiet=True)
nltk.download("averaged_perceptron_tagger_eng", quiet=True)

# -----------------------
# Simple NP-based keyphrase extractor
# (Adj)* + Noun+
# -----------------------
def extract_keyphrases(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = nltk.word_tokenize(text)
    tagged = nltk.pos_tag(tokens)

    keyphrases = []
    current = []

    for word, tag in tagged:
        if tag in ("JJ", "JJR", "JJS", "NN", "NNS", "NNP", "NNPS"):
            current.append(word)
        else:
            if current:
                keyphrases.append(" ".join(current))
                current = []
    if current:
        keyphrases.append(" ".join(current))

    # remove empty strings and duplicates while preserving order
    seen = set()
    out = []
    for kp in keyphrases:
        kp = kp.strip()
        if kp and kp not in seen:
            out.append(kp)
            seen.add(kp)
    return out

#  (edit this)
TITLE = "Divide and Rule_ A Strategy of Power, Control, and Consequence"

# -----------------------
# DB Connection (adjust credentials/path if needed)
# -----------------------
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

truncate_sql = "TRUNCATE TABLE table10"
cur.execute(truncate_sql)
# -----------------------
# Read sentences from table1 in order
# -----------------------
cur.execute("SELECT id, sentence FROM table1 ORDER BY id ASC;")
rows = cur.fetchall()

sentence_ids = [r[0] for r in rows]
sentence_texts = [r[1] for r in rows]

# Extract title phrases
title_phrases = extract_keyphrases(TITLE)
if not title_phrases:
    print("No title keyphrases extracted from title. All TitleSim scores will be 0.")
    title_phrases = []

# prepare regex patterns for each title phrase (word-boundary, case-insensitive)
title_patterns = []
for tp in title_phrases:
    esc = re.escape(tp)
    pattern = re.compile(r"\b" + esc + r"\b", flags=re.IGNORECASE)
    title_patterns.append((tp, pattern))

# -----------------------
# Count matches per sentence and total matches in document
# -----------------------
matches_per_sentence = []
total_matches = 0

for s in sentence_texts:
    s_count = 0
    for tp, pat in title_patterns:
        # If the phrase appears multiple times in the same sentence, count each occurrence:
        found = pat.findall(s)
        if found:
            s_count += len(found)
    matches_per_sentence.append(s_count)
    total_matches += s_count

# Avoid division by zero
if total_matches == 0:
    print("Warning: No title-phrase matches found in document. All TitleSim scores set to 0.")
    total_matches = 0


insert_sql = "REPLACE INTO table10 (id, TitleSimScore) VALUES (%s, %s)"

for sid, match_count in zip(sentence_ids, matches_per_sentence):
    if total_matches == 0:
        score = 0.0
    else:
        score = match_count / total_matches
    cur.execute(insert_sql, (sid, round(score, 4)))

conn.commit()
cur.close()
conn.close()

print(f"Inserted {len(sentence_ids)} TitleSim scores into table10.")
print(f"Title phrases used ({len(title_phrases)}): {title_phrases}")
