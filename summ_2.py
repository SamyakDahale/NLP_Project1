import pymysql as mysql
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

A = int(input("Specify percentage of sentences required for level2 summary"))
A = A/100

conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()


# Load merged table
df = pd.read_sql("SELECT * FROM table_merged", conn)

# ---------------------------------------
# PARAMETERS
# ---------------------------------------
TOTAL_SENT = len(df)
TARGET_25 = int(TOTAL_SENT * A)
TOP_10 = int(TOTAL_SENT * 0.10)

first_para = df["parano"].min()
last_para  = df["parano"].max()

# ---------------------------------------
# 1.1 – TOP 10% SENTENCES OVERALL
# ---------------------------------------
df_sorted = df.sort_values("sentence_score", ascending=False)
selected = df_sorted.head(TOP_10).copy()

selected_ids = set(selected["id"])

# ---------------------------------------
# 1.2 – TOP 2 FROM FIRST & LAST PARAGRAPH
# ---------------------------------------
extra = []

for para in [first_para, last_para]:

    para_df = df[df["parano"] == para].sort_values("sentence_score", ascending=False)

    top2 = para_df.head(2)

    for _, row in top2.iterrows():
        if row["id"] not in selected_ids:
            extra.append(row)
            selected_ids.add(row["id"])

selected = pd.concat([selected, pd.DataFrame(extra)], ignore_index=True)

# ---------------------------------------
# 1.3 – FIND PARAGRAPHS STILL MISSING
# ---------------------------------------
present_paras = set(selected["parano"])
all_paras = set(df["parano"])

missing_paras = all_paras - present_paras - {first_para, last_para}

# ---------------------------------------
# 1.4 – ADD BEST SENTENCE FROM MISSING PARAGRAPHS
# ---------------------------------------
extra2 = []

for para in missing_paras:
    para_df = df[df["parano"] == para].sort_values("sentence_score", ascending=False)

    if not para_df.empty:
        best = para_df.iloc[0]

        if best["id"] not in selected_ids:
            extra2.append(best)
            selected_ids.add(best["id"])

selected = pd.concat([selected, pd.DataFrame(extra2)], ignore_index=True)

# ---------------------------------------
# 1.5 – ADD 2nd BEST SENTENCES UNTIL 25%
# ---------------------------------------
while len(selected) < TARGET_25:

    added_flag = False

    for para in sorted(all_paras):

        if para in [first_para, last_para]:
            continue

        para_df = df[df["parano"] == para].sort_values("sentence_score", ascending=False)

        if len(para_df) > 1:

            second_best = para_df.iloc[1]

            if second_best["id"] not in selected_ids:

                selected = pd.concat([selected, pd.DataFrame([second_best])], ignore_index=True)
                selected_ids.add(second_best["id"])
                added_flag = True

        if len(selected) >= TARGET_25:
            break

    if not added_flag:
        break


# SEMANTIC DEDUPLICATION (REMOVE SIMILAR SENTENCES)
# ---------------------------------------

# load model once
model = SentenceTransformer("all-MiniLM-L6-v2")

# embed sentences
sentences = selected["sentence"].tolist()
embeddings = model.encode(sentences, convert_to_numpy=True, normalize_embeddings=True)

# threshold for similarity (0.82–0.90 typical)
SIM_THRESHOLD = 0.85

keep_indices = []
discard_indices = set()

for i in range(len(sentences)):
    if i in discard_indices:
        continue

    keep_indices.append(i)

    for j in range(i + 1, len(sentences)):
        if j in discard_indices:
            continue

        sim = np.dot(embeddings[i], embeddings[j])  # fast cosine (both normalized)

        if sim >= SIM_THRESHOLD:
            # j is too similar to i → discard j
            discard_indices.add(j)

# filter selected dataframe
selected = selected.iloc[keep_indices].reset_index(drop=True)

print("Removed similar sentences. Final count:", len(selected))


# ---------------------------------------
# REFILL UNTIL EXACT 25% AGAIN
# ---------------------------------------

current_count = len(selected)
missing = TARGET_25 - current_count

if missing > 0:
    print(f"Refilling {missing} sentences...")

    # get ids already selected
    selected_ids = set(selected["id"])

    # iterate df_sorted AFTER the original top 25%
    refill_candidates = df_sorted.iloc[TARGET_25:]   # rows starting from 26th

    added_rows = []

    for _, row in refill_candidates.iterrows():

        if len(added_rows) >= missing:
            break

        if row["id"] in selected_ids:
            continue

        # ✔ semantic check AGAIN for each candidate
        candidate_emb = model.encode([row["sentence"]], convert_to_numpy=True, normalize_embeddings=True)[0]

        too_similar = False
        for sel_sentence in selected["sentence"]:
            sel_emb = model.encode([sel_sentence], convert_to_numpy=True, normalize_embeddings=True)[0]
            sim = np.dot(candidate_emb, sel_emb)

            if sim >= SIM_THRESHOLD:
                too_similar = True
                break

        if not too_similar:
            added_rows.append(row)
            selected_ids.add(row["id"])

    if added_rows:
        selected = pd.concat([selected, pd.DataFrame(added_rows)], ignore_index=True)

print("Final selected sentences after refill:", len(selected))

# ---------------------------------------
# FORCE EXACT 25% COUNT
# ---------------------------------------
selected = selected.sort_values("sentence_score", ascending=False).head(TARGET_25)
selected = selected.reset_index(drop=True)

print("Final selected sentences (exact 25%):", len(selected))

# ---------------------------------------
# SAVE TO MYSQL
# ---------------------------------------
cur.execute("DROP TABLE IF EXISTS table_summary_level2;")

# create table by using TEXT for all columns
cols = ", ".join([f"`{col}` TEXT" for col in selected.columns])
cur.execute(f"CREATE TABLE table_summary_level2 ({cols});")

# insert rows
for _, row in selected.iterrows():
    placeholders = ", ".join(["%s"] * len(row))
    insert_q = f"INSERT INTO table_summary_level2 VALUES ({placeholders})"
    cur.execute(insert_q, tuple(map(str, row.values)))

conn.commit()

print("Level 2 summary created successfully!")
print("Total selected sentences:", len(selected))
print("TOTAL_SENT =", TOTAL_SENT)
print(f"TARGET top {A*100} =", TARGET_25)


