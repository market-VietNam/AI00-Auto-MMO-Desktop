from contextlib import closing
import sqlite3
from huey import SqliteHuey, crontab
from ai00.scheduler_gate import tick

def build(huey_path, ledger_path, principal, handler):
    """Trusted local mock worker. No external side effects."""
    huey = SqliteHuey("safe-ai02", filename=str(huey_path))
    @huey.periodic_task(crontab(minute="*"))
    def poll():
        with closing(sqlite3.connect(ledger_path, timeout=10)) as db:
            return tick(db, principal, handler) is not None
    return huey
