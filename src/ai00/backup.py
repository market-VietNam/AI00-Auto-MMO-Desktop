"""Offline local backup/restore to a new file; never overwrite."""
import sqlite3
from pathlib import Path
from contextlib import closing

def copy_database(source, destination):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if not source.is_file() or source == destination:
        raise ValueError("invalid source or destination")
    with destination.open("xb"):
        pass
    try:
        with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True)) as src, closing(sqlite3.connect(destination)) as dst:
            src.backup(dst)
            if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("integrity check failed")
    except BaseException:
        destination.unlink(missing_ok=True)
        raise
