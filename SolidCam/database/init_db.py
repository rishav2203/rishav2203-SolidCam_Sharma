import sqlite3
from pathlib import Path

def initialize_database(db_path='solidcam.db'):
    # Create database directory if it doesn't exist
    Path('database').mkdir(exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Read and execute schema SQL
    with open('database/schema.sql', 'r') as f:
        schema_sql = f.read()
    cursor.executescript(schema_sql)
    
    # Load reseller data if available
    reseller_data_path = Path('data/resellers/resellers.csv')
    if reseller_data_path.exists():
        import csv
        with open(reseller_data_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cursor.execute(
                    "INSERT INTO resellers (name, contact, email, regions, capabilities) VALUES (?, ?, ?, ?, ?)",
                    (row['name'], row['contact'], row['email'], row['regions'], row['capabilities'])
                )
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {db_path}")

if __name__ == "__main__":
    initialize_database()