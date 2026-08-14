import sqlite3

def migrate():
    print("Starting migration...")
    conn = sqlite3.connect('sql_app.db')
    cursor = conn.cursor()
    
    # Add new columns with defaults
    try:
        cursor.execute("ALTER TABLE histories ADD COLUMN modality VARCHAR DEFAULT 'Chest X-ray'")
        print("Added modality column")
    except sqlite3.OperationalError as e:
        print(f"Error adding modality: {e}")
        
    try:
        cursor.execute("ALTER TABLE histories ADD COLUMN model_name VARCHAR DEFAULT 'PneumoniaInference'")
        print("Added model_name column")
    except sqlite3.OperationalError as e:
        print(f"Error adding model_name: {e}")
        
    try:
        cursor.execute("ALTER TABLE histories ADD COLUMN model_version VARCHAR DEFAULT 'v1.0'")
        print("Added model_version column")
    except sqlite3.OperationalError as e:
        print(f"Error adding model_version: {e}")
        
    try:
        cursor.execute("ALTER TABLE histories ADD COLUMN status VARCHAR DEFAULT 'completed'")
        print("Added status column")
    except sqlite3.OperationalError as e:
        print(f"Error adding status: {e}")
        
    conn.commit()
    
    # Verify records
    cursor.execute("SELECT id, modality, model_name, model_version, status FROM histories LIMIT 5")
    rows = cursor.fetchall()
    print("Sample records after migration:")
    for r in rows:
        print(r)
        
    # Check total rows
    cursor.execute("SELECT COUNT(*) FROM histories")
    count = cursor.fetchone()[0]
    print(f"Total preserved records: {count}")
    
    conn.close()

if __name__ == '__main__':
    migrate()
