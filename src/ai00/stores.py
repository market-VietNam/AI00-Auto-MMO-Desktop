"""Local mock workspace registry; no external account creation."""
import sqlite3
import uuid

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS stores (id TEXT PRIMARY KEY, name TEXT UNIQUE NOT NULL, active INTEGER NOT NULL DEFAULT 0)")
    db.commit()

def bulk_create(db, prefix, count):
    if not prefix.strip() or not 1 <= count <= 100:
        raise ValueError("Invalid prefix or count")
    with db:
        for i in range(1, count + 1):
            db.execute("INSERT INTO stores(id,name) VALUES (?,?) ON CONFLICT(name) DO NOTHING", (str(uuid.uuid4()), f"{prefix}-{i:02d}"))
    return list_stores(db)

def list_stores(db):
    return db.execute("SELECT id,name,active FROM stores ORDER BY name").fetchall()

def set_active(db, active, store_id=None):
    with db:
        if store_id is None:
            db.execute("UPDATE stores SET active=?", (int(active),))
        else:
            db.execute("UPDATE stores SET active=? WHERE id=?", (int(active), store_id))
