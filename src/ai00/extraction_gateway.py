"""Offline A07 prototype. No network transport or credentials."""
import sqlite3
import uuid
import datetime
import hashlib
import json

COST = {"page":100,"browser":800,"search":1100,"json":3000}
CAP = 800000

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS extraction_reservations (id TEXT PRIMARY KEY, workspace TEXT NOT NULL, period TEXT NOT NULL, units INTEGER NOT NULL)")
    db.execute('CREATE TABLE IF NOT EXISTS extraction_cache (workspace TEXT NOT NULL, cache_key TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(workspace,cache_key))')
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

def cached_mock(db, principal, workspace, operation, resource):
    """Scoped deterministic mock cache; no external request."""
    from ai00.security import authorize
    authorize(principal, workspace)
    if operation not in COST or not isinstance(resource,str) or not resource or len(resource)>2048:
        raise ValueError("invalid mock resource")
    period=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime("%Y-%m")
    key=hashlib.sha256(json.dumps([period,operation,resource]).encode()).hexdigest()
    db.execute("BEGIN IMMEDIATE")
    try:
        row=db.execute("SELECT payload FROM extraction_cache WHERE workspace=? AND cache_key=?",(workspace,key)).fetchone()
        if row:
            db.commit()
            return json.loads(row[0])
        used=db.execute("SELECT COALESCE(SUM(units),0) FROM extraction_reservations WHERE period=?",(period,)).fetchone()[0]
        if used+COST[operation]>CAP:
            raise PermissionError("mock credit cap")
        token=uuid.uuid4().hex
        result={"id":token,"simulated":True,"units":COST[operation]}
        db.execute("INSERT INTO extraction_reservations VALUES (?,?,?,?)",(token,workspace,period,COST[operation]))
        db.execute("INSERT INTO extraction_cache VALUES (?,?,?)",(workspace,key,json.dumps(result)))
        db.commit()
        return result
    except BaseException:
        db.rollback()
        raise
