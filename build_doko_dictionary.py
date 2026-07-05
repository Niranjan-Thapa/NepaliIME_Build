import sqlite3
import pandas as pd
import re

# Remote raw URL from Team-Naya's GitHub
CSV_URL = "https://raw.githubusercontent.com/Team-Naya/nlp-doko/main/occurences.csv"
OUTPUT_DB_PATH = "dictionary.db"

def generate_latin_keystrokes(text):
    """
    Transforms Devanagari words into phonetic Roman keys
    Matches the exact logic used inside your Swift keyboard engine.
    """
    consonants = {
        'क': 'ka', 'ख': 'kha', 'ग': 'ga', 'घ': 'gha', 'ङ': 'nga',
        'च': 'cha', 'छ': 'chha', 'ज': 'ja', 'झ': 'jha', 'ञ': 'yna',
        'ट': 'ta', 'ठ': 'tha', 'ड': 'da', 'ढ': 'dha', 'ण': 'na',
        'त': 'ta', 'थ': 'tha', 'द': 'da', 'ध': 'dha', 'न': 'na',
        'प': 'pa', 'फ': 'pha', 'ब': 'ba', 'भ': 'bha', 'म': 'ma',
        'य': 'ya', 'र': 'ra', 'ल': 'la', 'व': 'va', 'श': 'sha',
        'ष': 'sha', 'स': 'sa', 'ह': 'ha', 'क्ष': 'kshya', 'त्र': 'tra', 'ज्ञ': 'gyan'
    }
    
    matras = {
        'ा': 'a', 'ि': 'i', 'ी': 'i', 'ु': 'u', 'ू': 'u',
        'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au', 'ं': 'n', 'ँ': 'n'
    }
    
    vowels = {
        'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'i', 'उ': 'u', 'ऊ': 'u',
        'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au'
    }

    roman = ""
    i = 0
    while i < len(text):
        char = text[i]
        
        if char in vowels:
            roman += vowels[char]
            i += 1
            continue
            
        if char in consonants:
            base_roman = consonants[char]
            if i + 1 < len(text):
                next_char = text[i + 1]
                if next_char in matras:
                    roman += base_roman[:-1] + matras[next_char]
                    i += 2
                    continue
                elif next_char == '्':
                    roman += base_roman[:-1]
                    i += 2
                    continue
            roman += base_roman
            i += 1
            continue
            
        if char != '्':
            roman += char
        i += 1
        
    return roman.lower()

def compile_doko_database():
    print(f"Downloading and reading occurrences.csv directly from GitHub...")
    try:
        # Pandas can stream csv data straight from a URL
        df = pd.read_csv(CSV_URL)
    except Exception as e:
        print(f"Error fetching data from GitHub: {e}")
        print("Tip: If the connection fails, download the file manually and pass the local path instead.")
        return

    print("Initializing SQLite database layer...")
    conn = sqlite3.connect(OUTPUT_DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dictionary (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roman_input TEXT NOT NULL,
        devanagari_output TEXT NOT NULL,
        frequency INTEGER DEFAULT 1
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_roman_input ON dictionary(roman_input);")
    
    insert_batch = []
    print("Mapping entries to custom keyboard keystrokes...")
    
    # Check the column header names inside Team-Naya's file (typically 'word' and 'occurrence' or indices)
    # If the file doesn't use headers, we'll access via index fallback
    word_col = df.columns[0]
    freq_col = df.columns[1]
    
    for idx, row in df.iterrows():
        word = str(row[word_col]).strip()
        
        # Safely capture frequency parsing errors
        try:
            freq = int(row[freq_col])
        except (ValueError, TypeError):
            freq = 1
            
        # Ensure it contains actual Devanagari characters and isn't just numbers/punctuation
        if not re.search(r'[\u0900-\u097F]', word):
            continue
            
        # Ignore extremely long sentences erroneously parsed as single tokens or single stray symbols
        if len(word) < 2 and word not in ["म", "र", "त", "नै"]:
            continue
            
        roman_keys = generate_latin_keystrokes(word)
        if roman_keys:
            insert_batch.append((roman_keys, word, freq))
            
        # Batch commit every 10k items for performance optimization
        if len(insert_batch) >= 10000:
            cursor.executemany("""
                INSERT INTO dictionary (roman_input, devanagari_output, frequency)
                VALUES (?, ?, ?);
            """, insert_batch)
            conn.commit()
            insert_batch = []
            print(f"Processed {idx} records...")

    # Flush the remaining values
    if insert_batch:
        cursor.executemany("""
            INSERT INTO dictionary (roman_input, devanagari_output, frequency)
            VALUES (?, ?, ?);
        """, insert_batch)
        conn.commit()

    conn.close()
    print(f"\nSuccess! Your predictive dictionary database has been generated at '{OUTPUT_DB_PATH}'.")

if __name__ == "__main__":
    compile_doko_database()