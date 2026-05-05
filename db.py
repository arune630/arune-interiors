import sqlite3

# ✅ Create connection
conn = sqlite3.connect("leads.db", check_same_thread=False)

# ✅ Create cursor
cursor = conn.cursor()

# ✅ Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS leads (
    chat_id TEXT,
    name TEXT,
    location TEXT,
    property TEXT,
    budget INTEGER,
    timeline TEXT,
    status TEXT,
    last_followup INTEGER DEFAULT 0
)
""")

conn.commit()

# ✅ Save function
def save_lead(data):
    cursor.execute("""
    INSERT INTO leads VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["chat_id"],
        data["name"],
        data["location"],
        data["property"],
        data["budget"],
        data["timeline"],
        data["status"],
        0
    ))
    conn.commit()