import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "disruption.db"


def create_dummy_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript("""
    PRAGMA foreign_keys = ON;
    CREATE TABLE IF NOT EXISTS flights (
      id TEXT PRIMARY KEY, flight_number TEXT UNIQUE NOT NULL, origin TEXT NOT NULL,
      destination TEXT NOT NULL, scheduled_departure TEXT NOT NULL, status TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS passengers (
      id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT,
      preferred_language TEXT NOT NULL DEFAULT 'en', is_vip INTEGER NOT NULL DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS crew (
      id TEXT PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL, base TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS assets (
      id TEXT PRIMARY KEY, asset_code TEXT UNIQUE NOT NULL, type TEXT NOT NULL,
      location TEXT NOT NULL, health_score REAL NOT NULL, status TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS disruptions (
      id TEXT PRIMARY KEY, source TEXT NOT NULL, category TEXT NOT NOT NULL,
      title TEXT NOT NULL, description TEXT NOT NULL, location TEXT NOT NULL,
      severity TEXT NOT NULL, status TEXT NOT NULL, detected_at TEXT NOT NULL
    );
    """.replace("category TEXT NOT NOT NULL", "category TEXT NOT NULL"))

    cur.execute("DELETE FROM flights")
    cur.execute("DELETE FROM passengers")
    cur.execute("DELETE FROM crew")
    cur.execute("DELETE FROM assets")

    for i in range(1, 101):
        origin = "MAA" if i <= 60 else ("DEL", "BOM", "BLR")[i % 3]
        destination = ("DEL", "BOM", "BLR", "SIN", "DXB")[i % 5]
        cur.execute("INSERT INTO flights VALUES (?, ?, ?, ?, ?, ?)",
                    (f"FLT-{i:03}", f"AI{100+i}", origin, destination, "2026-11-28T18:00:00Z", "DELAYED" if i <= 17 else "ON_TIME"))
    for i in range(1, 5001):
        cur.execute("INSERT INTO passengers VALUES (?, ?, ?, ?, ?, ?)",
                    (f"PAX-{i:04}", f"Passenger {i}", f"passenger{i}@example.com", f"+917000{i:07}", ("en", "ta", "hi", "fr")[i % 4], int(i % 250 == 0)))
    for i in range(1, 501):
        cur.execute("INSERT INTO crew VALUES (?, ?, ?, ?)",
                    (f"CRW-{i:03}", f"Crew Member {i}", ("Captain", "First Officer", "Cabin Crew", "Engineer")[i % 4], "MAA"))
    for i in range(1, 51):
        cur.execute("INSERT INTO assets VALUES (?, ?, ?, ?, ?, ?)",
                    (f"AST-{i:02}", f"R1-ASSET-{i:02}", ("Runway Lighting", "Engine", "Pushback Tractor", "Baggage Belt")[i % 4], "MAA", 98-(i%12), "DEGRADED" if i % 17 == 0 else "HEALTHY"))
    conn.commit()
    counts = {table: cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] for table in ("flights", "passengers", "crew", "assets")}
    conn.close()
    print({"database": str(DB_PATH), **counts})


if __name__ == "__main__":
    create_dummy_db()
