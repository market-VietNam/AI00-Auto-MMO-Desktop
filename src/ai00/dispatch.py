from ai00.security import dispatch_allowed

def initialize(db):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS safety (id INTEGER PRIMARY KEY CHECK(id=1), stopped INTEGER NOT NULL CHECK(stopped IN (0,1)))")
        db.execute("INSERT OR IGNORE INTO safety VALUES (1,1)")

def set_stopped(db, stopped):
    if type(stopped) is not bool:
        raise ValueError("boolean required")
    with db:
        db.execute("UPDATE safety SET stopped=? WHERE id=1",(int(stopped),))

def run_mock(db, principal, store_id, handler):
    raise PermissionError("legacy dispatch disabled; use bound queue")

def _run_mock(db, principal, store_id, handler):
    row=db.execute("SELECT stopped FROM safety WHERE id=1").fetchone()
    if not dispatch_allowed(db,principal,store_id,stopped=not(row and row[0]==0)):
        raise PermissionError("dispatch stopped")
    return handler(store_id)
