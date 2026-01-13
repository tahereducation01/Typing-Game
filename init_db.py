import sqlite3

conn = sqlite3.connect("typing_game.db")
with open("schema.sql", "r") as f:
    conn.executescript(f.read())

conn.close()
print("Typing game DB initialized")
