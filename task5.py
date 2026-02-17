#Number Score calculations   2.7
import pymysql as mysql
import re

conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

truncate_sql = "TRUNCATE TABLE table5"
cur.execute(truncate_sql)

# --- Fetch all sentences from table1 ---
cur.execute("SELECT id, sentence FROM table1 ORDER BY id")
rows = cur.fetchall()

# --- Helper: count numeric tokens in a sentence ---
def count_numbers(text):
    # Count continuous digits as one number, e.g., "19" = 1, "1 9" = 2
    return len(re.findall(r'\b\d+\b', text))

# --- Compute total numbers in the whole document ---
total_numbers = sum(count_numbers(sentence) for _, sentence in rows)
if total_numbers == 0:
    print("No numbers found in the document. All numscore will be 0.")
    total_numbers = 1  # Avoid division by zero

# --- Compute and insert numscore ---
insert_sql = "REPLACE INTO table5 (id, numscore) VALUES (%s, %s)"
count = 0

for sid, sentence in rows:
    sent_numbers = count_numbers(sentence)
    numscore = sent_numbers / total_numbers
    cur.execute(insert_sql, (sid, round(numscore, 4)))
    count += 1

conn.commit()
cur.close()
conn.close()

print(f"Inserted {count} numscore records into table5 (IDs aligned with table1).")
