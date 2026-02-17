# Sentence location score

import pymysql as mysql
import math
import re

# Connect to MySQL
conn = mysql.connect(
    host="localhost",
    user="root",
    password="samyakSQL123",
    database="jnec",
    charset="utf8mb4",
    autocommit=True
)
cur = conn.cursor()

truncate_sql = "TRUNCATE TABLE table4"
    
cur.execute(truncate_sql)

# Fetch rows from table1 in order
cur.execute("SELECT id, parano, ParagraphSentenceId FROM table1 ORDER BY id")
rows = cur.fetchall()

insert_sql = "REPLACE INTO table4 (id, locationscore) VALUES (%s, %s)"

all_paranos = [r[1] for r in rows]

first_p = min(all_paranos)
last_p = max(all_paranos) 
print("first_p =", first_p)
print("last_p  =", last_p)

count = 0
for sid, parano, ParagraphSentenceId in rows:
    
    p_no = parano
    s_no = ParagraphSentenceId

    # Safeguard: if s_no is 0 (couldn't parse), set to 1 to avoid division by zero
    if s_no <= 0:
        s_no = 1

    if p_no == first_p and s_no == 1:
        score = 3.0
    elif p_no == last_p and s_no == 1:
        score = 2.0
    elif s_no == 1:
        score = 1.0
    elif p_no == first_p or p_no == last_p:
        score = 1.0 / math.sqrt(s_no)
    else:
        score = 1.0 / math.sqrt(s_no + (p_no ** 2))

    cur.execute(insert_sql, (sid, round(score, 4)))
    count += 1

conn.commit()
cur.close()
conn.close()

print(f" Inserted/updated {count} rows into table4 (IDs match table1).")
