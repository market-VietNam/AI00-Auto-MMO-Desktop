"""Single-worker offline queue adapter; never invokes real platform APIs."""
import uuid
import time
from ai00.security import authorize
from ai00.binding_gate import run_bound_mock
from a02_queue import claim, finish
from ai00.worker_supervisor import run_supervised

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS job_bindings (job_id TEXT PRIMARY KEY, revision TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS review_log (job_id TEXT PRIMARY KEY, store TEXT NOT NULL, reason TEXT NOT NULL, recorded REAL NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS worker_attempts (job_id TEXT NOT NULL, token TEXT PRIMARY KEY, store TEXT NOT NULL, state TEXT NOT NULL)")
    db.commit()

def enqueue(db, principal, store, revision, idem):
    authorize(principal, store)
    if not idem:
        raise ValueError("missing idempotency key")
    db.execute("BEGIN IMMEDIATE")
    try:
        if not db.execute("SELECT 1 FROM workspace_bindings WHERE workspace=? AND revision=? AND enabled=1",(store,revision)).fetchone():
            raise PermissionError("binding unavailable")
        key = revision + ":" + idem
        db.execute("INSERT OR IGNORE INTO jobs(id,store,idem) VALUES (?,?,?)",(uuid.uuid4().hex,store,key))
        job = db.execute("SELECT id FROM jobs WHERE store=? AND idem=?",(store,key)).fetchone()[0]
        db.execute("INSERT OR IGNORE INTO job_bindings VALUES (?,?)",(job,revision))
        db.commit()
        return job
    except BaseException:
        db.rollback()
        raise

def switch(db, principal, store, old, platform, account, ref):
    authorize(principal, store)
    if not platform or not account or str(uuid.UUID(ref)) != ref:
        raise ValueError("invalid binding")
    db.execute("BEGIN IMMEDIATE")
    try:
        if db.execute("SELECT 1 FROM worker_attempts WHERE store=? AND state='uncertain'",(store,)).fetchone():
            raise PermissionError("worker exit unconfirmed")
        if db.execute("SELECT 1 FROM jobs WHERE store=? AND state IN ('running','review')",(store,)).fetchone():
            raise PermissionError("unresolved job")
        row = db.execute("SELECT platform,account FROM workspace_bindings WHERE workspace=? AND revision=? AND enabled=0",(store,old)).fetchone()
        if row is None:
            raise PermissionError("stop binding first")
        new = uuid.uuid4().hex
        db.execute("INSERT OR IGNORE INTO binding_history VALUES (?,?,?,?)",(store,old,*row))
        db.execute("UPDATE workspace_bindings SET platform=?,account=?,credential_ref=?,revision=? WHERE workspace=?",(platform,account,ref,new,store))
        db.execute("INSERT INTO binding_history VALUES (?,?,?,?)",(store,new,platform,account))
        db.execute("UPDATE jobs SET state='review' WHERE store=? AND state='queued'",(store,))
        db.commit()
        return new
    except BaseException:
        db.rollback()
        raise

def tick(db, principal, handler):
    if db.execute("SELECT stopped FROM safety WHERE id=1").fetchone() != (0,):
        return None
    if db.execute("SELECT 1 FROM worker_attempts WHERE state='uncertain'").fetchone():
        return None
    task = claim(db)
    if task is None:
        return None
    row = db.execute("SELECT revision FROM job_bindings WHERE job_id=?",(task["task_id"],)).fetchone()
    if row is None:
        raise PermissionError("unbound job")
    task["binding_revision"] = row[0]
    def fence():
        if not db.execute("SELECT 1 FROM jobs WHERE id=? AND store=? AND token=? AND state='running' AND lease>?",(task["task_id"],task["store_id"],task["attempt_id"],time.time())).fetchone():
            raise PermissionError("expired worker fence")
        if db.execute("SELECT stopped FROM safety WHERE id=1").fetchone() != (0,):
            raise PermissionError("kill switch")
        if not db.execute("SELECT 1 FROM workspace_bindings WHERE workspace=? AND revision=? AND enabled=1",(task["store_id"],task["binding_revision"])).fetchone():
            raise PermissionError("binding revoked")
    def fenced(payload):
        db.execute("BEGIN IMMEDIATE")
        try:
            fence()
            db.execute("INSERT INTO worker_attempts VALUES (?,?,?,'uncertain')",(task["task_id"],task["attempt_id"],task["store_id"]))
            db.commit()
        except BaseException:
            db.rollback()
            raise
        def confirmed_exit():
            with db:
                db.execute("UPDATE worker_attempts SET state='exited' WHERE token=?",(task["attempt_id"],))
        run_supervised(payload,fence,on_exit=confirmed_exit)
        fence()
        return handler(payload)
    result = run_bound_mock(db,principal,task,fenced)
    if not finish(db,task,bool(result)):
        raise RuntimeError("uncertain completion")
    return task

def resolve_review(db, principal, store, job_id, reason):
    """Explicit discard only; never replay an uncertain job."""
    authorize(principal, store)
    if reason not in ("mock_worker_stopped", "mock_discard_confirmed"):
        raise ValueError("explicit mock review reason required")
    with db:
        if db.execute("SELECT 1 FROM worker_attempts WHERE job_id=? AND state='uncertain'",(job_id,)).fetchone():
            raise PermissionError("worker exit unconfirmed")
        cur = db.execute("UPDATE jobs SET state='failed',token=NULL WHERE id=? AND store=? AND state='review'",(job_id,store))
        if cur.rowcount != 1:
            raise PermissionError("not a scoped review job")
        db.execute("INSERT INTO review_log VALUES (?,?,?,?)",(job_id,store,reason,time.time()))
