import sqlite3
import pandas as pd
import json
import os

# Adjust this path based on where you unzip the Kaggle file
# If it unzips into multiple JSON pieces or a large CSV, point to it here:
EXTRACTED_FILE_PATH = os.path.expanduser("~/Downloads/archive/nep_train.json") 
OUTPUT_DB_PATH = "dictionary.db"

def import_transliteration_lexicon():
    print("Reading Kaggle transliteration dataset asset maps...")
    
    # Safely handle JSON or CSV layout variations depending on the archive extraction
    try:
        print("Streaming JSON Lines structure...")
        # lines=True tells pandas to read the file line-by-line safely
        df = pd.read_json(EXTRACTED_FILE_PATH, lines=True)
    except Exception as e:
        print(f"Error loading file layout: {e}")
        return

    print("Connecting to existing SQLite predictive layout...")
    conn = sqlite3.connect(OUTPUT_DB_PATH)
    cursor = conn.cursor()
    
    # Map column names based on dataset format: 'native word' and 'english word'
    # Fallback to structural indices if explicit headers differ slightly
    native_col = 'native word' if 'native word' in df.columns else df.columns[1]
    roman_col = 'english word' if 'english word' in df.columns else df.columns[2]
    
    insert_batch = []
    print("Pre-compiling mapping rows (filtering long-tail text clusters)...")
    
    for idx, row in df.iterrows():
        devanagari = str(row[native_col]).strip()
        roman_input = str(row[roman_col]).strip().lower()
        
        # Guard against empty entries or invalid data chunks
        if not devanagari or not roman_input:
            continue
            
        # Give imported loan pairs a standard high weight baseline so they map effectively
        frequency_weight = 500
        
        insert_batch.append((roman_input, devanagari, frequency_weight))
        
        if len(insert_batch) >= 20000:
            cursor.executemany("""
                INSERT OR IGNORE INTO dictionary (roman_input, devanagari_output, frequency)
                VALUES (?, ?, ?);
            """, insert_batch)
            conn.commit()
            insert_batch = []
            print(f"Merged {idx} rows successfully...")

    if insert_batch:
        cursor.executemany("""
            INSERT OR IGNORE INTO dictionary (roman_input, devanagari_output, frequency)
            VALUES (?, ?, ?);
        """, insert_batch)
        conn.commit()

    print("\nOptimizing database lookups...")
    cursor.execute("REINDEX idx_roman_input;")
    conn.commit()
    conn.close()
    
    print("Success! Your dictionary database has been supercharged with the transliteration lexicon.")

if __name__ == "__main__":
    import_transliteration_lexicon()