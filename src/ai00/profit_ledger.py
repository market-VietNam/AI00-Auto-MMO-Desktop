"""Offline ledger; recorded fixtures are not verified platform settlements."""
from ai00.security import authorize

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS profit_events (workspace TEXT NOT NULL, event_id TEXT NOT NULL, kind TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount>=0), PRIMARY KEY(workspace,event_id))")
    db.commit()

def record(db, principal, workspace, event_id, kind, amount):
    authorize(principal,workspace)
    if not isinstance(event_id,str) or not event_id or len(event_id)>128:
        raise ValueError("invalid event id")
    if kind not in ("received","cost","reversal") or type(amount) is not int or not 0<=amount<=10**12:
        raise ValueError("invalid event")
    db.execute("BEGIN IMMEDIATE")
    try:
        row=db.execute("SELECT kind,amount FROM profit_events WHERE workspace=? AND event_id=?",(workspace,event_id)).fetchone()
        if row is None:
            db.execute("INSERT INTO profit_events VALUES (?,?,?,?)",(workspace,event_id,kind,amount))
        elif row!=(kind,amount):
            raise ValueError("conflicting event")
        db.commit()
    except BaseException:
        db.rollback()
        raise

def totals(db, principal, workspace):
    authorize(principal,workspace)
    sums=dict(db.execute("SELECT kind,SUM(amount) FROM profit_events WHERE workspace=? GROUP BY kind",(workspace,)))
    return {"received_vnd":sums.get("received"),"cost_vnd":sums.get("cost"),"reversal_vnd":sums.get("reversal"),"complete":False}
