# task 3 =  Determine the length score (2.4)

import pymysql as mysql
import re
import numpy as np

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


truncate_sql = "TRUNCATE TABLE table3"
    
cur.execute(truncate_sql)

# Step 1: Fetch all processed sentences from table1
cur.execute("SELECT sentence FROM table1")
rows = cur.fetchall()

# Step 2: Count words for each sentence
sentence_lengths = [len(re.findall(r'\b\w+\b', row[0])) for row in rows]

# Step 3: Find maximum sentence length
max_length = max(sentence_lengths)

# Step 4: Compute length scores
length_scores = [round(l / max_length, 4) for l in sentence_lengths]

# Step 5: Compute IQR
Q1 = np.percentile(length_scores, 25)
Q3 = np.percentile(length_scores, 75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

# Step 6: Prepare insert
insert_sql = "INSERT INTO table3 (lenscore, isoutlier) VALUES (%s, %s)"

# Step 7: Insert each record
for score in length_scores:
    is_outlier = 1 if (score < lower_bound or score > upper_bound) else 0
    cur.execute(insert_sql, (score, is_outlier))

conn.commit()
cur.close()
conn.close()

print(f"Inserted {len(length_scores)} rows into table3 with IQR-based outlier detection.")
