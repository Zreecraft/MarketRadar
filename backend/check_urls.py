import sqlite3
conn = sqlite3.connect('marketradar.db')
c = conn.cursor()
c.execute("SELECT id, shopee_url FROM products WHERE shopee_url LIKE '%tokopedia%' LIMIT 3")
for r in c.fetchall():
    print(f"Product {r[0]}: {r[1]}")
conn.close()
