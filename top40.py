import pymysql as mysql
import math

A = int(input("Specify percentage of sentences required for level1 summary"))
A = A/100

# -------------------------------------------
# MYSQL CONNECTION
# -------------------------------------------
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

# -------------------------------------------
# CREATE TABLE
# -------------------------------------------
create_table = """
CREATE TABLE IF NOT EXISTS table_top40 (
    id INT PRIMARY KEY, 
    parano INT,
    ParagraphSentenceId INT,
    sentence TEXT,
    sentence_score FLOAT
);
"""
cur.execute(create_table)


truncate_sql = "TRUNCATE TABLE table_top40"
cur.execute(truncate_sql)

# -------------------------------------------
# FETCH ALL SENTENCES FROM table_merged
# -------------------------------------------
cur.execute("""
    SELECT id, parano, ParagraphSentenceId, sentence, sentence_score 
    FROM table_merged 
    ORDER BY sentence_score DESC
""")
rows = cur.fetchall()

total_rows = len(rows)
top_n = math.ceil(total_rows * A)

print(f"Total rows = {total_rows}")
print(f"Selecting top {A*100}% ⇒ {top_n} sentences")

# -------------------------------------------
# WRITE ALL SENTENCES TO TXT FILE
# -------------------------------------------
output_file = "Divide and Rule_ A Strategy of Power, Control, and Consequence TOP 60.txt"

with open(output_file, "w", encoding="utf-8") as f:
    for r in rows:
        f.write(r[3].strip() + "\n")

print(f"All sentences written to {output_file}")

# -------------------------------------------
# CLEAR OLD DATA
# -------------------------------------------
cur.execute("TRUNCATE TABLE table_top40")

# -------------------------------------------
# INSERT TOP 40%
# -------------------------------------------
insert_query = """
INSERT INTO table_top40 (id, parano, ParagraphSentenceId, sentence, sentence_score)
VALUES (%s, %s, %s, %s, %s)
"""

for r in rows[:top_n]:
    cur.execute(insert_query, (r[0], r[1], r[2], r[3], r[4]))

print(f"Top {A*100} percent sentences inserted into table_top40")

cur.close()
conn.close()
