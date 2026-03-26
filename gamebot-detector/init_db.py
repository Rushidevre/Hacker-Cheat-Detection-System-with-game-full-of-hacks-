#!/usr/bin/env python3
"""
Initialize database for Flask app
"""

import sqlite3
import os

def init_database():
    """Initialize the database with required tables"""
    db_path = 'database.db'
    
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
    
    # Insert some test data
    cursor.execute('''
    INSERT INTO gameplay (player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', ('TestPlayer', 0.25, 0.75, 500, 5.0, 0))
    
    conn.commit()
    conn.close()
    
    print(f"Database initialized successfully at: {db_path}")
    return True

if __name__ == "__main__":
    init_database()
