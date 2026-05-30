import sqlite3
import csv
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")
CSV_PATH = os.path.join(DATA_DIR, "pokemon.csv")
DB_PATH = os.path.join(DATA_DIR, "pokemon_stats.db")


def init_db():
    if not os.path.exists(CSV_PATH):
        print(f"WARNING: {CSV_PATH} not found. PokeStats will have no data.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pokemon_stats (
            pokedex_number INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            type1 TEXT,
            type2 TEXT,
            total INTEGER,
            hp INTEGER,
            attack INTEGER,
            defense INTEGER,
            sp_atk INTEGER,
            sp_def INTEGER,
            speed INTEGER,
            generation INTEGER,
            legendary INTEGER
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM pokemon_stats")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                name = row["Name"].strip().lower()
                cursor.execute(
                    "INSERT OR IGNORE INTO pokemon_stats VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        int(row["#"]),
                        name,
                        row.get("Type 1", ""),
                        row.get("Type 2", ""),
                        int(row.get("Total", 0)),
                        int(row.get("HP", 0)),
                        int(row.get("Attack", 0)),
                        int(row.get("Defense", 0)),
                        int(row.get("Sp. Atk", 0)),
                        int(row.get("Sp. Def", 0)),
                        int(row.get("Speed", 0)),
                        int(row.get("Generation", 0)),
                        1 if row.get("Legendary", "False") == "True" else 0,
                    ),
                )
            except (ValueError, KeyError):
                continue

    conn.commit()
    conn.close()
    print(f"PokeStats DB initialized from {CSV_PATH}")


def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def query_pokemon(name: str) -> dict | None:
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM pokemon_stats WHERE name = ?", (name.lower().strip(),)
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    return {
        "name": row["name"],
        "type1": row["type1"],
        "type2": row["type2"],
        "stats": {
            "hp": row["hp"],
            "attack": row["attack"],
            "defense": row["defense"],
            "sp_atk": row["sp_atk"],
            "sp_def": row["sp_def"],
            "speed": row["speed"],
            "total": row["total"],
        },
        "generation": row["generation"],
        "legendary": bool(row["legendary"]),
    }
