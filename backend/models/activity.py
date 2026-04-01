"""Activity tracking model."""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'database.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_activity_table():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            operation_type TEXT NOT NULL,
            operation_detail TEXT,
            input_preview TEXT,
            result_preview TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()


def log_activity(user_id, operation_type, operation_detail=None, input_preview=None, result_preview=None):
    conn = get_db()
    conn.execute(
        '''INSERT INTO activities (user_id, operation_type, operation_detail, input_preview, result_preview) 
           VALUES (?, ?, ?, ?, ?)''',
        (user_id, operation_type, operation_detail, 
         (input_preview[:100] if input_preview else None),
         (result_preview[:100] if result_preview else None))
    )
    conn.commit()
    conn.close()


def get_user_activities(user_id, limit=20):
    conn = get_db()
    activities = conn.execute(
        'SELECT * FROM activities WHERE user_id = ? ORDER BY created_at DESC LIMIT ?',
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(a) for a in activities]


def get_user_stats(user_id):
    conn = get_db()
    
    total = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ?', (user_id,)
    ).fetchone()['count']
    
    encrypt_count = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ? AND operation_type = ?',
        (user_id, 'encrypt')
    ).fetchone()['count']
    
    decrypt_count = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ? AND operation_type = ?',
        (user_id, 'decrypt')
    ).fetchone()['count']
    
    hash_count = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ? AND operation_type = ?',
        (user_id, 'hash')
    ).fetchone()['count']
    
    sign_count = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ? AND operation_type = ?',
        (user_id, 'sign')
    ).fetchone()['count']
    
    verify_count = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ? AND operation_type = ?',
        (user_id, 'verify')
    ).fetchone()['count']
    
    bruteforce_count = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ? AND operation_type = ?',
        (user_id, 'bruteforce')
    ).fetchone()['count']
    
    file_encrypt_count = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ? AND operation_type = ?',
        (user_id, 'file_encrypt')
    ).fetchone()['count']
    
    file_decrypt_count = conn.execute(
        'SELECT COUNT(*) as count FROM activities WHERE user_id = ? AND operation_type = ?',
        (user_id, 'file_decrypt')
    ).fetchone()['count']
    
    last_activity = conn.execute(
        'SELECT created_at FROM activities WHERE user_id = ? ORDER BY created_at DESC LIMIT 1',
        (user_id,)
    ).fetchone()
    
    conn.close()
    
    return {
        'total': total,
        'encrypt': encrypt_count,
        'decrypt': decrypt_count,
        'hash': hash_count,
        'sign': sign_count,
        'verify': verify_count,
        'bruteforce': bruteforce_count,
        'file_encrypt': file_encrypt_count,
        'file_decrypt': file_decrypt_count,
        'last_activity': last_activity['created_at'] if last_activity else None
    }
