import json
import sqlite3
from datetime import datetime

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('positions.db', check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS position_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                wallet_address TEXT NOT NULL,
                positions_data TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
    
    def save_snapshot(self, wallet_address, positions_data):
        cursor = self.conn.cursor()
        cursor.execute(
            'INSERT INTO position_snapshots (wallet_address, positions_data) VALUES (?, ?)',
            (wallet_address, json.dumps(positions_data))
        )
        self.conn.commit()
    
    def get_last_snapshot(self, wallet_address):
        cursor = self.conn.cursor()
        cursor.execute(
            'SELECT positions_data FROM position_snapshots WHERE wallet_address = ? ORDER BY timestamp DESC LIMIT 1',
            (wallet_address,)
        )
        result = cursor.fetchone()
        return json.loads(result[0]) if result else None