"""Offline A07 prototype. No network transport or credentials."""
import sqlite3
import uuid

COST = {"page":100,"browser":800,"search":1100,"json":3000}
CAP = 800000

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS extraction_reservations (id TEXT PRIMARY KEY, workspace TEXT NOT NULL, period TEXT NOT NULL, units INTEGER NOT NULL)")
    db.commit()

def reserve_mock(db, principal, workspace, period, operation):
    from ai00.security import authorize
    authorize(principal, workspace)
    if operation not in COST:
        raise PermissionError("operation not allowed")
    if not isinstance(period,str) or len(period)!=7:
        raise ValueError("invalid period")
    db.execute("BEGIN IMMEDIATE")
    try:
        used=db.execute("SELECT COALESCE(SUM(units),0) FROM extraction_reservations WHERE period=?",(period,)).fetchone()[0]
        if used+COST[operation]>CAP:
            raise PermissionError("mock credit cap")
        token=uuid.uuid4().hex
        db.execute("INSERT INTO extraction_reservations VALUES (?,?,?,?)",(token,workspace,period,COST[operation]))
        db.commit()
        return {"id":token,"simulated":True,"units":COST[operation]}
    except BaseException:
        db.rollback()
        raise

def extract_live(*args, **kwargs):
    raise PermissionError("live extraction disabled")
