import sqlite3
import datetime
import json
import threading

class AssistantDB:
    def __init__(self):
        self.db_path = 'assistant.db'
        self.local = threading.local()
        self.create_tables()
    
    def get_connection(self):
        """Get thread-local database connection"""
        if not hasattr(self.local, 'conn'):
            self.local.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.local.cursor = self.local.conn.cursor()
        return self.local.conn, self.local.cursor
    
    def create_tables(self):
        conn, cursor = self.get_connection()
        
        # Conversation history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                user_query TEXT,
                assistant_response TEXT
            )
        ''')
        
        # Memory/Notes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE,
                value TEXT,
                timestamp TEXT
            )
        ''')
        
        # User profile
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profile (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        conn.commit()
    
    def save_conversation(self, user_query, assistant_response):
        conn, cursor = self.get_connection()
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            INSERT INTO conversations (timestamp, user_query, assistant_response)
            VALUES (?, ?, ?)
        ''', (timestamp, user_query, assistant_response))
        conn.commit()
    
    def get_recent_conversations(self, limit=5):
        conn, cursor = self.get_connection()
        cursor.execute('''
            SELECT timestamp, user_query, assistant_response 
            FROM conversations 
            ORDER BY id DESC 
            LIMIT ?
        ''', (limit,))
        return cursor.fetchall()
    
    def remember(self, key, value):
        conn, cursor = self.get_connection()
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            INSERT OR REPLACE INTO memory (key, value, timestamp)
            VALUES (?, ?, ?)
        ''', (key, value, timestamp))
        conn.commit()
    
    def recall(self, key):
        conn, cursor = self.get_connection()
        cursor.execute('SELECT value FROM memory WHERE key = ?', (key,))
        result = cursor.fetchone()
        return result[0] if result else None
    
    def get_all_memories(self):
        conn, cursor = self.get_connection()
        cursor.execute('SELECT key, value FROM memory')
        return cursor.fetchall()
    
    def set_profile(self, key, value):
        conn, cursor = self.get_connection()
        cursor.execute('''
            INSERT OR REPLACE INTO user_profile (key, value)
            VALUES (?, ?)
        ''', (key, value))
        conn.commit()
    
    def get_profile(self, key):
        conn, cursor = self.get_connection()
        cursor.execute('SELECT value FROM user_profile WHERE key = ?', (key,))
        result = cursor.fetchone()
        return result[0] if result else None
    
    def close(self):
        if hasattr(self.local, 'conn'):
            self.local.conn.close()
