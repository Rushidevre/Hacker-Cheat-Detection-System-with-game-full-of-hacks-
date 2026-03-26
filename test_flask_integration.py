#!/usr/bin/env python3
"""
Test Flask Integration
"""

import sys
import os

# Add the gamebot-detector to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'gamebot-detector'))

from data_collector import insert_gameplay_record

def test_database_insert():
    """Test inserting data into database"""
    print("🧪 Testing database insertion...")
    
    try:
        # Insert test data
        insert_gameplay_record(
            'TestPlayer',
            0.25,
            0.75,
            500,
            5.0,
            0  # Human
        )
        
        insert_gameplay_record(
            'TestBot',
            0.05,
            0.98,
            1200,
            15.0,
            1  # Bot
        )
        
        print("✅ Database insertion test passed!")
        
        # Check data
        import sqlite3
        conn = sqlite3.connect('gamebot-detector/database.db')
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM gameplay')
        count = cursor.fetchone()[0]
        print(f"📊 Total records in database: {count}")
        
        cursor.execute('SELECT * FROM gameplay ORDER BY timestamp DESC LIMIT 3')
        records = cursor.fetchall()
        print("📋 Recent records:")
        for record in records:
            print(f"   {record}")
        
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Database insertion test failed: {e}")
        return False

if __name__ == "__main__":
    test_database_insert()
