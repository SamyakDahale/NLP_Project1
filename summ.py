import pymysql as mysql
import pandas as pd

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
TARGET_25 = int(TOTAL_SENT * 0.25)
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

# ---------------------------------------
# 1.6 – LIMIT EXACTLY TO 25%
# ---------------------------------------
selected = selected.head(TARGET_25)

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