import sqlite3
from flask import current_app, g

SCHEMA = '''
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS users(
 id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
 password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user'
 CHECK(role IN ('admin','user')), created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS documents(
 id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER NOT NULL REFERENCES users(id),
 original_name TEXT NOT NULL, stored_name TEXT UNIQUE NOT NULL, mime_type TEXT NOT NULL,
 size_bytes INTEGER NOT NULL, sha256 TEXT NOT NULL, wrapped_key BLOB NOT NULL,
 wrap_nonce BLOB NOT NULL, file_nonce BLOB NOT NULL,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS permissions(
 id INTEGER PRIMARY KEY AUTOINCREMENT, document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 permission TEXT NOT NULL CHECK(permission IN ('viewer','editor')), expires_at TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(document_id,user_id)
);
CREATE TABLE IF NOT EXISTS audit_logs(
 id INTEGER PRIMARY KEY AUTOINCREMENT, actor_id INTEGER, action TEXT NOT NULL,
 target_type TEXT NOT NULL, target_id TEXT, details TEXT NOT NULL,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP, previous_hash TEXT NOT NULL, entry_hash TEXT NOT NULL
);
'''

def get_db():
    if "db" not in g:
        conn = sqlite3.connect(current_app.config["DATABASE"])
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        g.db = conn
    return g.db

def close_db(_=None):
    db = g.pop("db", None)
    if db: db.close()

def init_db(app):
    with app.app_context():
        get_db().executescript(SCHEMA)
        get_db().commit()
        app.teardown_appcontext(close_db)
