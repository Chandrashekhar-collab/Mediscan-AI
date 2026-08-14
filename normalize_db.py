import sqlite3

def normalize_confidence():
    conn = sqlite3.connect('sql_app.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, confidence_score FROM histories")
    rows = cursor.fetchall()
    
    for row_id, score in rows:
        if score > 1.0:
            new_score = score / 100.0
            cursor.execute("UPDATE histories SET confidence_score = ? WHERE id = ?", (new_score, row_id))
            
    conn.commit()
    conn.close()
    print("Database confidence scores normalized to 0.0 - 1.0")

if __name__ == "__main__":
    normalize_confidence()
