import pandas as pd
import sqlite3
import os

# File paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(SCRIPT_DIR, 'telegram_data.csv')
DB_FILE = os.path.join(SCRIPT_DIR, 'telegram_data.db')

print("Starting CSV to SQLite conversion...")
print(f"CSV file: {CSV_FILE}")
print(f"Database file: {DB_FILE}")
print("="*80)

# Delete old database if it exists
if os.path.exists(DB_FILE):
    print("Removing old database...")
    os.remove(DB_FILE)

# Connect to SQLite database
conn = sqlite3.connect(DB_FILE)

# Read CSV in chunks and write to database
chunk_size = 100000  # Process 100k rows at a time
chunk_number = 0

print(f"\nProcessing CSV in chunks of {chunk_size:,} rows...")
print("This may take several minutes...\n")

try:
    for chunk in pd.read_csv(CSV_FILE, sep=';', chunksize=chunk_size):
        chunk_number += 1
        
        # Write chunk to SQLite
        chunk.to_sql('telegram_users', conn, if_exists='append', index=False)
        
        rows_processed = chunk_number * chunk_size
        print(f"Processed {rows_processed:,} rows... (Chunk {chunk_number})")
    
    print("\n" + "="*80)
    print("✓ Conversion complete!")
    
    # Verify the data
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM telegram_users")
    total_rows = cursor.fetchone()[0]
    print(f"✓ Total rows in database: {total_rows:,}")
    
    # Show column names
    cursor.execute("PRAGMA table_info(telegram_users)")
    columns = [row[1] for row in cursor.fetchall()]
    print(f"✓ Columns: {columns}")
    
    # Create indexes for faster searching
    print("\nCreating indexes for faster searches...")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_username ON telegram_users(username)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_phone ON telegram_users(phone)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_account_id ON telegram_users(account_id)")
    conn.commit()
    print("✓ Indexes created!")
    
except Exception as e:
    print(f"\n✗ Error during conversion: {e}")
finally:
    conn.close()

print("\n" + "="*80)
print("Database is ready to use!")
print(f"Location: {DB_FILE}")