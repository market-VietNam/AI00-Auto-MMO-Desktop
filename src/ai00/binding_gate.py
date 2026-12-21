"""Mock-only dispatch boundary; trusted supervisor supplies principal."""
from ai00.security import authorize
from ai00.dispatch import _run_mock
from ai00 import workspace_registry as registry

def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS binding_history (
        workspace TEXT NOT NULL, revision TEXT NOT NULL,
        platform TEXT NOT NULL, account TEXT NOT NULL,
        PRIMARY KEY(workspace,revision))""")
    db.commit()

def remember(db, principal, workspace, revision):
    authorize(principal, workspace)
    platform, account, _, _ = registry.read(db, workspace, revision)
    with db:
        db.execute("INSERT OR IGNORE INTO binding_history VALUES (?,?,?,?)",
                   (workspace,revision,platform,account))

def run_bound_mock(db, principal, task, handler):
    workspace = task["store_id"]
    authorize(principal, workspace)
    revision = task["binding_revision"]
    def guarded(_):
        platform, account, _, enabled = registry.read(db, workspace, revision)
        if enabled != 1:
            raise PermissionError("binding disabled")
        return handler({"store_id":workspace,"platform":platform,
                        "account":account,"binding_revision":revision,
                        "simulated":True})
    return _run_mock(db, principal, workspace, guarded)
