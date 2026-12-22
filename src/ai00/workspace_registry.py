"""Offline registry; references are UUIDs, never credentials."""
import sqlite3
import uuid

def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS workspace_bindings (
        workspace TEXT PRIMARY KEY, platform TEXT NOT NULL,
        account TEXT NOT NULL, credential_ref TEXT NOT NULL,
        revision TEXT NOT NULL, enabled INTEGER NOT NULL DEFAULT 0)""")
    db.commit()

def bind(db, workspace, platform, account, credential_ref, expected_revision=None):
    if not all(isinstance(x,str) and x.strip() for x in (workspace, platform, account)):
        raise ValueError("invalid identity")
    if str(uuid.UUID(credential_ref)) != credential_ref:
        raise ValueError("canonical opaque UUID required")
    revision = uuid.uuid4().hex
    with db:
        if expected_revision is None:
            db.execute("INSERT INTO workspace_bindings VALUES (?,?,?,?,?,0)",
                       (workspace,platform,account,credential_ref,revision))
        else:
            cur = db.execute("""UPDATE workspace_bindings SET platform=?,account=?,
                credential_ref=?,revision=?,enabled=0 WHERE workspace=? AND revision=? AND enabled=0""",
                (platform,account,credential_ref,revision,workspace,expected_revision))
            if cur.rowcount != 1:
                raise PermissionError("stop workspace or refresh revision")
    return revision

def read(db, workspace, revision):
    row = db.execute("""SELECT platform,account,credential_ref,enabled
        FROM workspace_bindings WHERE workspace=? AND revision=?""",(workspace,revision)).fetchone()
    if row is None:
        raise PermissionError("unknown or stale binding")
    return row

def set_enabled(db, workspace, revision, enabled):
    if type(enabled) is not bool:
        raise ValueError("boolean required")
    with db:
        cur = db.execute("UPDATE workspace_bindings SET enabled=? WHERE workspace=? AND revision=?",
                         (int(enabled),workspace,revision))
        if cur.rowcount != 1:
            raise PermissionError("unknown or stale binding")
