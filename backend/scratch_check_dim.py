import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(os.getenv("DATABASE_URL"))
cur = conn.cursor()

cur.execute("""
    SELECT atttypmod
    FROM pg_attribute
    WHERE attrelid = 'material_chunks'::regclass
    AND attname = 'embedding';
""")
row = cur.fetchone()
if row:
    print(f"Dimension: {row[0]}")
else:
    print("Column not found")

cur.close()
conn.close()
