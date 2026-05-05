import sqlite3
import requests

TOKEN = "8560842113:AAFxDpGDQdM0cJGyJpHqSM23qi6GNIS6ek0"

conn = sqlite3.connect("leads.db")
cursor = conn.cursor()

cursor.execute("SELECT chat_id, name FROM leads")
leads = cursor.fetchall()

for chat_id, name in leads:

    message = f"Hi {name} 👋\nAre you still planning your home interiors?\nWe have new design ideas for you 😊"

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    requests.post(url, data={
        "chat_id": chat_id,
        "text": message
    })

conn.close()