"""Local structured evidence store; no secrets or external services."""
import json
import sqlite3
from datetime import datetime, timezone
from urllib.parse import urlsplit

def initialize(db):
    db.execute("PRAGMA foreign_keys=ON")
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS evidence (
          store_id TEXT NOT NULL REFERENCES stores(id), evidence_id TEXT NOT NULL,
          source TEXT NOT NULL, observed_at TEXT NOT NULL, payload TEXT NOT NULL,
          PRIMARY KEY(store_id,evidence_id))""")

def save(db, store_id, evidence_id, source, payload):
    if not store_id or not evidence_id or not isinstance(payload, dict):
        raise ValueError("invalid evidence")
    url = urlsplit(source)
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError("use canonical public HTTPS source without credentials or query")
    data = json.dumps(payload, ensure_ascii=False, allow_nan=False)
    if len(data.encode("utf-8")) > 65536:
        raise ValueError("evidence too large")
    with db:
        db.execute("INSERT INTO evidence VALUES (?,?,?,?,?)",
                   (store_id,evidence_id,source,datetime.now(timezone.utc).isoformat(),data))

def read(db, store_id, evidence_id):
    if not store_id or not evidence_id:
        raise ValueError("scope required")
    row = db.execute("SELECT source,observed_at,payload FROM evidence WHERE store_id=? AND evidence_id=?",
                     (store_id,evidence_id)).fetchone()
    return None if row is None else {"source":row[0],"observed_at":row[1],"payload":json.loads(row[2])}
