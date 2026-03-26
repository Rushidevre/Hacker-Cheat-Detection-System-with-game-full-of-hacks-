import sqlite3
import datetime
import random

def init_database():
    """Initialize SQLite database and create gameplay table"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gameplay (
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
    print("Database initialized successfully!")

def insert_gameplay_record(player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot):
    """Insert a new gameplay record into the database"""
    # Ensure database is initialized
    init_database()
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO gameplay (player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot))
    
    conn.commit()
    conn.close()

def get_recent_records(limit=20):
    """Get the most recent gameplay records"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot, timestamp
        FROM gameplay
        ORDER BY timestamp DESC
        LIMIT ?
    ''', (limit,))
    
    records = cursor.fetchall()
    conn.close()
    return records

def get_all_records():
    """Get all gameplay records for training"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT reaction_time, accuracy, movement_speed, clicks_per_second, is_bot
        FROM gameplay
    ''')
    
    records = cursor.fetchall()
    conn.close()
    return records

def get_stats():
    """Get basic statistics from the database"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM gameplay')
    total_players = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM gameplay WHERE is_bot = 1')
    total_bots = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM gameplay WHERE is_bot = 0')
    total_humans = cursor.fetchone()[0]
    
    conn.close()
    return {
        'total_players': total_players,
        'total_bots': total_bots,
        'total_humans': total_humans
    }

if __name__ == "__main__":
    init_database()
    print("Data collector module ready!")
