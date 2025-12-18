import sqlite3
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(SCRIPT_DIR, 'telegram_data.db')

print("Checking database...")
print(f"Database file: {DB_FILE}")
print("="*80)

# Check if file exists
if not os.path.exists(DB_FILE):
    print("✗ Database file does NOT exist!")
    print("The conversion may have failed.")
else:
    # Check file size
    file_size = os.path.getsize(DB_FILE)
    file_size_mb = file_size / (1024 * 1024)
    print(f"✓ Database file exists")
    print(f"✓ File size: {file_size_mb:.2f} MB")
    
    if file_size_mb < 10:
        print("⚠ WARNING: File is very small! Conversion may have failed.")
    
    # Connect and check contents
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"\n✓ Tables found: {[t[0] for t in tables]}")
        
        # Check row count
        cursor.execute("SELECT COUNT(*) FROM telegram_users")
        total_rows = cursor.fetchone()[0]
        print(f"✓ Total rows: {total_rows:,}")
        
        # Check columns
        cursor.execute("PRAGMA table_info(telegram_users)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"✓ Columns: {columns}")
        
        # Show first 3 rows
        cursor.execute("SELECT * FROM telegram_users LIMIT 3")
        rows = cursor.fetchall()
        print(f"\n✓ Sample data (first 3 rows):")
        for i, row in enumerate(rows, 1):
            print(f"  Row {i}: {row}")
        
        conn.close()
        
        # Verify expected row count
        if total_rows == 71813577:
            print("\n" + "="*80)
            print("✓✓✓ SUCCESS! All 71,813,577 rows converted correctly!")
        elif total_rows < 1000:
            print("\n" + "="*80)
            print("⚠⚠⚠ WARNING: Only a few rows were converted!")
            print("The conversion likely failed or was interrupted.")
        else:
            print("\n" + "="*80)
            print(f"✓ Partial success: {total_rows:,} rows converted")
            print(f"Expected: 71,813,577 rows")
            
    except Exception as e:
        print(f"\n✗ Error reading database: {e}")

print("="*80)