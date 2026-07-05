import json
import sqlite3
import os

def create_offline_database():
    # Get the absolute directory where build_db.py lives
    base_dir = os.path.dirname(os.path.abspath(__file__))

    json_path = os.path.join(base_dir, 'data', 'dictionary.json')
    db_path = os.path.join(base_dir, 'data', 'nepali_dictionary.db')
    
    # Ensure the data directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # Ensure cleanup of previous builds
    if os.path.exists(db_path):
        os.remove(db_path)
        
    print("Reading dictionary.json data...")
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    # Connect to local SQLite file
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create the database schema
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dictionary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            romanized TEXT NOT NULL,
            devanagari TEXT NOT NULL,
            frequency INTEGER DEFAULT 0
        )
    ''')
    
    # Setup indexing for character prefix lookups (e.g., WHERE "nep%")
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_romanized ON dictionary (romanized)')
    
    # Process and map JSON items into SQL inserts
    insert_records = []
    for roman_key, matches in data['words'].items():
        for item in matches:
            insert_records.append((roman_key, item['devanagari'], item['frequency']))
            
    cursor.executemany(
        'INSERT INTO dictionary (romanized, devanagari, frequency) VALUES (?, ?, ?)', 
        insert_records
    )

    base_mappings = [
    ("a", "अ", 999999), ("b", "ब", 999999), ("c", "च", 999999), 
    ("d", "द", 999999), ("e", "ए", 999999), ("f", "फ", 999999), 
    ("g", "ग", 999999), ("h", "ह", 999999), ("i", "इ", 999999), 
    ("j", "ज", 999999), ("k", "क", 999999), ("l", "ल", 999999), 
    ("m", "म", 999999), ("n", "न", 999999), ("o", "ओ", 999999), 
    ("p", "प", 999999), ("q", "क्", 999999), ("r", "र", 999999), 
    ("s", "स", 999999), ("t", "त", 999999), ("u", "उ", 999999), 
    ("v", "व", 999999), ("w", "व", 999999), ("x", "क्ष", 999999), 
    ("y", "य", 999999), ("z", "ज", 999999)
    ]

    cursor.executemany('''
        INSERT OR REPLACE INTO dictionary (romanized, devanagari, frequency) 
        VALUES (?, ?, ?);
    ''', base_mappings)

    print("Successfully appended high-priority single letters to the dictionary!")

    conn.commit()
    conn.close()
    print(f"Successfully generated offline binary dataset at: {db_path}")

if __name__ == '__main__':
    create_offline_database()