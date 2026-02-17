
# Key phrase scores   2.1
import pymysql as mysql
import math
import re
import sys

# --- External libs: spaCy + pyTextRank ---
try:
    import spacy
    import pytextrank  # ensures pipe is available
except Exception as e:
    print("ERROR: spaCy and pytextrank must be installed. See header of this script for install instructions.")
    raise

manual_keywords = [ 
    "Colonial strategy",
    "Political power",
    "Social control",
    "Divide and conquer"


]

OUTPUT_FILENAME = "Divide and Rule_ A Strategy of Power, Control, and Consequence manual_keywords txt"  # hardcoded filename

try:
    with open(OUTPUT_FILENAME, "w", encoding="utf-8") as f:
        f.write("manual_keywords = [\n")
        for kw in manual_keywords:
            f.write(f'    "{kw}",\n')
        f.write("]\n")
    print(f"Manual keywords saved to '{OUTPUT_FILENAME}' in Python-list format.")
except Exception as e:
    print(f"Error writing manual keywords file: {e}")

DOC_TABLE = "table1"    # source sentences
OUT_TABLE = "table8"    # output table for keyphrase score

conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

truncate_sql = "TRUNCATE TABLE table8"
cur.execute(truncate_sql)

# -----------------------
# Fetch all sentences from table1 (ordered by id)
# -----------------------
cur.execute(f"SELECT id, sentence FROM {DOC_TABLE} ORDER BY id ASC;")
rows = cur.fetchall()
if not rows:
    print("No rows found in table1. Exiting.")
    sys.exit(1)

sentence_texts = [r[1] for r in rows]
sentence_ids = [r[0] for r in rows]

# Build a single document text for keyphrase extraction (preserve spacing)
document_text = " \n".join(sentence_texts)


nlp = spacy.load("en_core_web_sm")  # or larger model if available
# add PyTextRank to the pipeline (if already added, this is safe)
if "textrank" not in nlp.pipe_names:
    nlp.add_pipe("textrank")

doc = nlp(document_text)

# -----------------------
# Extract keyphrases (take all phrases returned)
# PyTextRank exposes ranked phrases in doc._.phrases (ordered)
phrases = []
seen = set()
for p in doc._.phrases:
    text = p.text.strip()
    key = text.lower()
    if key not in seen:
        seen.add(key)
        phrases.append(text)   # keep original-case text for later POS/NER checks

for kw in manual_keywords:
    key = kw.lower()
    if key not in seen:
        seen.add(key)
        phrases.append(kw)

KPd = len(phrases)
print(f"Extracted {KPd} unique keyphrases via PyTextRank.")

# If none extracted, exit gracefully
if KPd == 0:
    print("No keyphrases found. Inserting zeros for all sentences into table9.")
    
    cur.execute(f"DELETE FROM {OUT_TABLE};")
    insert_sql = f"INSERT INTO {OUT_TABLE} (id, KeyPhraseScore) VALUES (%s, %s)"
    for sid in sentence_ids:
        cur.execute(insert_sql, (sid, 0.0))
    conn.commit()
    cur.close()
    conn.close()
    sys.exit(0)

# -----------------------
# Precompute KP-level factors: SKP, KPF, KPL_sqrt, PNV
# -----------------------
# SKP: number of sentences containing the keyphrase
# We'll match phrases in sentences using word-boundary regex (case-insensitive)
def phrase_in_sentence(phrase, sentence):
    # sanitize phrase for regex, treat multiword phrase carefully
    # Use word boundaries around each token sequence
    esc = re.escape(phrase)
    # allow punctuation/whitespace differences: match as whole phrase with word boundaries
    # Use case-insensitive search
    pattern = r'\b' + esc + r'\b'
    return re.search(pattern, sentence, flags=re.IGNORECASE) is not None

# Build SKP counts
SKP_counts = {}
for kp in phrases:
    count = 0
    for s in sentence_texts:
        if phrase_in_sentence(kp, s):
            count += 1
    SKP_counts[kp] = count

# Compute KPd (already computed)
# KPF for each KP = SKP / KPd
KPF = {kp: (SKP_counts[kp] / KPd) for kp in phrases}

# KPL_sqrt = sqrt(number of words in keyphrase)
def kpl_sqrt(phrase_text):
    # count tokens by splitting on whitespace
    tokens = [t for t in re.split(r"\s+", phrase_text.strip()) if t]
    return math.sqrt(len(tokens)) if len(tokens) > 0 else 0.0

KPL_sqrt = {kp: kpl_sqrt(kp) for kp in phrases}

# PNV: 2 if any token in keyphrase is a proper noun OR if the phrase is recognized as an entity
PNV = {}
for kp in phrases:
    kp_doc = nlp(kp)
    is_proper = False
    # if any token is PROPN
    for tok in kp_doc:
        if tok.pos_ == "PROPN":
            is_proper = True
            break
    # or if the phrase matches an entity text
    if not is_proper:
        for ent in kp_doc.ents:
            if ent.text.lower() == kp.lower():
                is_proper = True
                break
    PNV[kp] = 2.0 if is_proper else 1.0

# Debug: print top 10 keyphrases and their computed factors
print("Sample KP factors (first 10):")
for kp in phrases[:10]:
    print(f"KP: '{kp}' | SKP:{SKP_counts[kp]} | KPF:{KPF[kp]:.4f} | KPL_sqrt:{KPL_sqrt[kp]:.4f} | PNV:{PNV[kp]}")

# -----------------------
# For each sentence, compute KeyPhraseScore
# -----------------------
score_per_sentence = []
# Pre-lower sentences for faster matching
lower_sentences = [s.lower() for s in sentence_texts]

for s_idx, s in enumerate(sentence_texts):
    total = 0.0
    s_lower = s.lower()
    for kp in phrases:
        # match presence: use phrase_in_sentence for robustness
        if phrase_in_sentence(kp, s):
            total += (KPF[kp] * KPL_sqrt[kp] * PNV[kp])
    score_per_sentence.append(total)

# Use REPLACE so reruns update values
insert_sql = f"REPLACE INTO {OUT_TABLE} (id, KeyPhraseScore) VALUES (%s, %s)"

for sid, score in zip(sentence_ids, score_per_sentence):
    cur.execute(insert_sql, (sid, round(score, 4)))

conn.commit()
print(f"Inserted {len(score_per_sentence)} KeyPhrase scores into {OUT_TABLE}.")

cur.close()
conn.close()
