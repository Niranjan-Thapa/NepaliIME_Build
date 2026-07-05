import sqlite3

DB_PATH = "dictionary.db"

def optimize_and_shrink():
    print("Connecting to dictionary.db...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Get initial size metrics
    cursor.execute("SELECT count(*) FROM dictionary;")
    initial_count = cursor.fetchone()[0]
    print(f"Current total records: {initial_count:,}")
    
    print("Pruning duplicate pairs and low-frequency noise...")
    
    cursor.execute("DROP TABLE IF EXISTS temp_dictionary;")
    # Create a temporary optimized table
    cursor.execute("""
    CREATE TABLE temp_dictionary (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roman_input TEXT NOT NULL,
        devanagari_output TEXT NOT NULL,
        frequency INTEGER DEFAULT 1
    );
    """)
    
    # Insert unique pairs with an intentional length cap
    # Max length of 8 characters cuts out massive compound word noise while keeping common vocabulary
    cursor.execute("""
    INSERT INTO temp_dictionary (roman_input, devanagari_output, frequency)
    SELECT roman_input, devanagari_output, MAX(frequency)
    FROM dictionary
    WHERE length(roman_input) >= 2 
      AND length(roman_input) <= 8
    GROUP BY roman_input, devanagari_output;
    """)
    
    # Swap tables
    cursor.execute("DROP TABLE dictionary;")
    cursor.execute("ALTER TABLE temp_dictionary RENAME TO dictionary;")
    
    print("Rebuilding clean indices for rapid prefix lookups...")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_roman_input ON dictionary(roman_input);")
    
    # 2. Re-verify record count
    cursor.execute("SELECT count(*) FROM dictionary;")
    final_count = cursor.fetchone()[0]
    print(f"Optimized total records: {final_count:,} (Removed {initial_count - final_count:,} rows)")
    conn.commit()

    # 3. CRUCIAL: Deflate the actual file size on disk
    print("Executing database VACUUM operation to compress the file...")
    conn.execute("VACUUM;")
    
    
    conn.close()
    print("Optimization Complete!")

if __name__ == "__main__":
    optimize_and_shrink()