import pymysql as mysql
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# -----------------------------
# DB CONFIG
# -----------------------------
DOC_TABLE = "table1"
FEATURE_TABLE = "table12"

conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

# -----------------------------
# DROP & CREATE FEATURE TABLE
# -----------------------------
cur.execute(f"DROP TABLE IF EXISTS {FEATURE_TABLE};")

cur.execute(f"""
    CREATE TABLE {FEATURE_TABLE} (
        sentence_id INT PRIMARY KEY,
        centrality_score DOUBLE NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
""")

# -----------------------------
# FETCH SENTENCES
# -----------------------------
cur.execute(f"""
    SELECT id, sentence
    FROM {DOC_TABLE}
    ORDER BY id ASC;
""")

rows = cur.fetchall()

sentence_ids = [row[0] for row in rows]
sentences = [row[1] for row in rows]

# -----------------------------
# TF-IDF VECTORISATION
# -----------------------------
vectorizer = TfidfVectorizer(
    stop_words="english",
    norm="l2"
)

tfidf_matrix = vectorizer.fit_transform(sentences)

# -----------------------------
# COSINE SIMILARITY GRAPH
# -----------------------------
similarity_matrix = cosine_similarity(tfidf_matrix)

# remove self-similarity
np.fill_diagonal(similarity_matrix, 0.0)

# -----------------------------
# SENTENCE CENTRALITY SCORE
# -----------------------------
N = similarity_matrix.shape[0]

if N > 1:
    centrality_scores = similarity_matrix.sum(axis=1) / (N - 1)
else:
    centrality_scores = np.array([1.0])

# -----------------------------
# OPTIONAL NORMALIZATION (0–1)
# -----------------------------
min_score = centrality_scores.min()
max_score = centrality_scores.max()

if max_score > min_score:
    centrality_scores = (centrality_scores - min_score) / (max_score - min_score)

# -----------------------------
# INSERT INTO MYSQL
# -----------------------------
insert_data = [
    (sentence_ids[i], round(float(centrality_scores[i]), 3))
    for i in range(len(sentence_ids))
]

cur.executemany(f"""
    INSERT INTO {FEATURE_TABLE} (sentence_id, centrality_score)
    VALUES (%s, %s);
""", insert_data)

# -----------------------------
# CLEANUP
# -----------------------------
cur.close()
conn.close()

print("Sentence centrality scores computed and stored successfully.")
