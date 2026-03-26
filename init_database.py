#!/usr/bin/env python3
"""
Initialize the gamebot-detector database
"""

import sqlite3
import os

def init_database():
    """Initialize the database with required tables"""
    db_path = os.path.join(os.path.dirname(__file__), 'gamebot-detector', 'database.db')
    
    # Remove old database if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print('Old database removed')
    
    # Create new database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create gameplay table
    cursor.execute('''
    CREATE TABLE gameplay (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_id TEXT NOT NULL,
        reaction_time REAL NOT NULL,
        accuracy REAL NOT NULL,
        movement_speed REAL NOT NULL,
        clicks_per_second REAL NOT NULL,
        is_bot INTEGER NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()
    
    print(f"Database initialized successfully at: {db_path}")
    return True

if __name__ == "__main__":
    init_database()
