"""Offline simulation only; no network, publishing or external effects."""
import json
from ai00.security import authorize
from ai00.cloud_mock import route

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS cloud_mock_results (workspace TEXT NOT NULL, job TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(workspace,job))")
    db.commit()

def execute(db, principal, workspace, job, *, local_available, cloud_allowed, free_quota_verified, ownership_clear):
    authorize(principal,workspace)
    if not isinstance(job,str) or not job or len(job)>128:
        raise ValueError("invalid job")
    decision=route(local_available=local_available,cloud_allowed=cloud_allowed,free_quota_verified=free_quota_verified,ownership_clear=ownership_clear)
    if decision!="cloud_mock":
        return {"state":decision,"simulated":True}
    db.execute("BEGIN IMMEDIATE")
    try:
        row=db.execute("SELECT payload FROM cloud_mock_results WHERE workspace=? AND job=?",(workspace,job)).fetchone()
        if row:
            result=json.loads(row[0])
        else:
            result={"state":"done","simulated":True,"job":job}
            db.execute("INSERT INTO cloud_mock_results VALUES (?,?,?)",(workspace,job,json.dumps(result)))
        db.commit()
        return result
    except BaseException:
        db.rollback()
        raise
