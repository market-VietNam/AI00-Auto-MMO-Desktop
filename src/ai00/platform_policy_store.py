"""Local supervisor-owned policy storage; never grants publication authority."""
from ai00.security import authorize
from ai00.workspace_registry import read

KEYS = ('width', 'height', 'max_duration_ms', 'max_title_chars')

def initialize(db):
    db.execute('CREATE TABLE IF NOT EXISTS platform_policies (workspace TEXT NOT NULL, revision TEXT NOT NULL, platform TEXT NOT NULL, account TEXT NOT NULL, width INTEGER NOT NULL, height INTEGER NOT NULL, max_duration_ms INTEGER NOT NULL, max_title_chars INTEGER NOT NULL, PRIMARY KEY(workspace, revision))')
    db.commit()

def install(db, principal, workspace, revision, limits):
    """Only the trusted local supervisor may call this configuration API."""
    authorize(principal, workspace)
    if not isinstance(limits, dict) or set(limits) != set(KEYS) or any(type(limits[k]) is not int or not 0 < limits[k] <= 2147483647 for k in KEYS):
        raise ValueError('invalid policy limits')
    db.execute('BEGIN IMMEDIATE')
    try:
        platform, account, _, _ = read(db, workspace, revision)
        db.execute('INSERT INTO platform_policies VALUES (?,?,?,?,?,?,?,?)', (workspace, revision, platform, account, *(limits[k] for k in KEYS)))
        db.commit()
    except BaseException:
        db.rollback()
        raise

def load(db, principal, workspace, revision):
    authorize(principal, workspace)
    row = db.execute('SELECT p.platform,p.account,p.width,p.height,p.max_duration_ms,p.max_title_chars FROM platform_policies p JOIN workspace_bindings b ON p.workspace=b.workspace AND p.revision=b.revision AND p.platform=b.platform AND p.account=b.account WHERE p.workspace=? AND p.revision=?', (workspace, revision)).fetchone()
    if row is None:
        raise PermissionError('missing or stale platform policy')
    return dict(workspace=workspace, revision=revision, platform=row[0], account=row[1], **dict(zip(KEYS,row[2:])))
