"""Durable, offline-only fixture control state; never grants posting authority."""
import json
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from ai00.security import authorize

SHOPS = ("fixture-a", "fixture-b")
STATES = ("idle", "running", "stopping", "review", "completed", "failed")

def now():
    return datetime.now(timezone.utc).isoformat()

class Workspace:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS desktop_runs (
                shop TEXT PRIMARY KEY, state TEXT NOT NULL, token TEXT,
                updated TEXT NOT NULL, report TEXT)""")
            db.execute("""CREATE TABLE IF NOT EXISTS desktop_previews (
                shop TEXT PRIMARY KEY, video BLOB NOT NULL)""")
            for shop in SHOPS:
                db.execute("INSERT OR IGNORE INTO desktop_runs VALUES (?,'idle',NULL,?,NULL)", (shop, now()))

    def connect(self):
        return sqlite3.connect(self.path, timeout=5)

    def _scope(self, principal, shop):
        authorize(principal, shop)
        if shop not in SHOPS:
            raise PermissionError("fixture workspace only")

    def start(self, principal, shop):
        self._scope(principal, shop)
        token = uuid.uuid4().hex
        with closing(self.connect()) as db, db:
            changed = db.execute("""UPDATE desktop_runs SET state='running',token=?,updated=?,report=NULL
                WHERE shop=? AND state IN ('idle','completed','failed')""", (token, now(), shop))
            if changed.rowcount != 1:
                raise PermissionError("workspace busy or requires recovery")
            db.execute("DELETE FROM desktop_previews WHERE shop=?", (shop,))
        return token

    def fence(self, principal, shop, token):
        self._scope(principal, shop)
        with closing(self.connect()) as db:
            if db.execute("SELECT state,token FROM desktop_runs WHERE shop=?", (shop,)).fetchone() != ("running", token):
                raise PermissionError("fixture stopped or stale run")

    def stop(self, principal, shop):
        self._scope(principal, shop)
        with closing(self.connect()) as db, db:
            return db.execute("UPDATE desktop_runs SET state='stopping',updated=? WHERE shop=? AND state='running'", (now(), shop)).rowcount == 1

    def finish(self, principal, shop, token, report=None, video=None):
        """Call only after local worker returned; stopped work is discarded."""
        self._scope(principal, shop)
        safe = None
        if report is not None:
            if type(report["cache_reuse"]) is not bool or type(report["video_bytes"]) is not int or report["video_bytes"] <= 0:
                raise ValueError("invalid fixture report")
            if type(video) is not bytes or not 0<len(video)<=16*1024*1024 or len(video)!=report["video_bytes"]:
                raise ValueError("invalid preview")
            safe = json.dumps({"cache_reuse": report["cache_reuse"], "video_bytes": report["video_bytes"]})
        with closing(self.connect()) as db, db:
            changed = db.execute("""UPDATE desktop_runs SET
                state=CASE WHEN state='stopping' THEN 'review' ELSE ? END,
                report=CASE WHEN state='running' THEN ? ELSE NULL END,
                token=NULL, updated=? WHERE shop=? AND token=? AND state IN ('running','stopping')""",
                ("completed" if safe else "failed", safe, now(), shop, token))
            if changed.rowcount != 1:
                raise PermissionError("stale completion")
            if safe and db.execute("SELECT state FROM desktop_runs WHERE shop=?", (shop,)).fetchone() == ("completed",):
                db.execute("INSERT OR REPLACE INTO desktop_previews VALUES (?,?)", (shop,video))

    def preview(self, principal, shop):
        self._scope(principal, shop)
        with closing(self.connect()) as db:
            row = db.execute("""SELECT video FROM desktop_previews p JOIN desktop_runs r
                ON p.shop=r.shop WHERE p.shop=? AND r.state='completed'""", (shop,)).fetchone()
        return row[0] if row else None

    def abandon(self, principal, shop):
        """Explicit operator assertion that previous local process is no longer running."""
        self._scope(principal, shop)
        with closing(self.connect()) as db, db:
            return db.execute("""UPDATE desktop_runs SET state='review',token=NULL,report=NULL,updated=?
                WHERE shop=? AND state IN ('running','stopping')""", (now(), shop)).rowcount == 1

    def discard(self, principal, shop):
        self._scope(principal, shop)
        with closing(self.connect()) as db, db:
            if db.execute("UPDATE desktop_runs SET state='idle',updated=? WHERE shop=? AND state='review'", (now(), shop)).rowcount != 1:
                raise PermissionError("not in recovery review")

    def status(self, principal, shop):
        self._scope(principal, shop)
        with closing(self.connect()) as db:
            state, updated, report = db.execute("SELECT state,updated,report FROM desktop_runs WHERE shop=?", (shop,)).fetchone()
        return dict(schema_version=1, workspace=shop, state=state, updated_at=updated,
                    mode="offline_fixture", live_api=False, paid=False, external_action_allowed=False,
                    result=json.loads(report) if report else None)

    def export(self, principal, shop, destination):
        snapshot = self.status(principal, shop)
        with Path(destination).open("x", encoding="utf-8") as out:
            json.dump(snapshot, out, indent=2)
