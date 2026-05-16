import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "scria_memory.db")

def init_memory_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historical_disruptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event TEXT,
            location TEXT,
            impact TEXT,
            mitigation_strategy TEXT,
            effectiveness TEXT
        )
    """)
    
    # Seed data if empty
    cursor.execute("SELECT COUNT(*) FROM historical_disruptions")
    if cursor.fetchone()[0] == 0:
        seed_data = [
            ("Typhoon Gaemi", "Taiwan", "Port closures, semiconductor delays", "Reroute via Kaohsiung port", "High"),
            ("Suez Canal Obstruction", "Egypt", "Global shipping backlog", "Slow steaming, alternate Cape route", "Medium"),
            ("Port of LA Strike", "USA", "West Coast logistics freeze", "Shift to East Coast rail", "High")
        ]
        cursor.executemany("""
            INSERT INTO historical_disruptions (event, location, impact, mitigation_strategy, effectiveness)
            VALUES (?, ?, ?, ?, ?)
        """, seed_data)
    
    conn.commit()
    conn.close()

def query_historical_memory(query: str = ""):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if query:
        cursor.execute("SELECT * FROM historical_disruptions WHERE location LIKE ? OR event LIKE ?", (f"%{query}%", f"%{query}%"))
    else:
        cursor.execute("SELECT * FROM historical_disruptions")
    results = cursor.fetchall()
    conn.close()
    return results

if __name__ == "__main__":
    init_memory_db()
