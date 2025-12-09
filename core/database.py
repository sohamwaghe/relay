import sqlite3
import datetime
import json
from config import DB_PATH

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    
    # Tickets table
    c.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            source TEXT,
            status TEXT DEFAULT 'new',
            classification TEXT,
            response_draft TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Documents table (metadata for RAG)
    c.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT UNIQUE,
            processed BOOLEAN DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def save_ticket(content, source="manual"):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO tickets (content, source) VALUES (?, ?)", (content, source))
    ticket_id = c.lastrowid
    conn.commit()
    conn.close()
    return ticket_id

def update_ticket(ticket_id, classification=None, response_draft=None, status=None):
    conn = get_connection()
    c = conn.cursor()
    updates = []
    params = []
    
    if classification:
        updates.append("classification = ?")
        params.append(classification)
    if response_draft:
        updates.append("response_draft = ?")
        params.append(response_draft)
    if status:
        updates.append("status = ?")
        params.append(status)
        
    updates.append("updated_at = ?")
    params.append(datetime.datetime.now())
    
    params.append(ticket_id)
    
    query = f"UPDATE tickets SET {', '.join(updates)} WHERE id = ?"
    c.execute(query, params)
    conn.commit()
    conn.close()

def get_unprocessed_tickets():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, content FROM tickets WHERE status = 'new'")
    rows = c.fetchall()
    conn.close()
    return rows
