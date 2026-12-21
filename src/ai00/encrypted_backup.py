from contextlib import closing
from pathlib import Path
import sqlite3
from cryptography.fernet import Fernet

MAX_BYTES = 16 * 1024 * 1024

def _check(db):
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("invalid database")

def _write_new(path, data):
    path = Path(path)
    with path.open("xb") as out:
        try:
            out.write(data)
            out.flush()
        except BaseException:
            out.close()
            path.unlink()
            raise

def encrypt_backup(source, destination, key):
    source = Path(source).resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    cipher = Fernet(key)
    with closing(sqlite3.connect(source.as_uri()+"?mode=ro", uri=True)) as src:
        with closing(sqlite3.connect(":memory:")) as snapshot:
            src.execute("BEGIN")
            pages = src.execute("PRAGMA page_count").fetchone()[0]
            size = src.execute("PRAGMA page_size").fetchone()[0]
            if pages * size > MAX_BYTES:
                raise ValueError("database exceeds backup limit")
            src.backup(snapshot)
            _check(snapshot)
            data = snapshot.serialize()
            if len(data) > MAX_BYTES:
                raise ValueError("database exceeds backup limit")
            _write_new(destination, cipher.encrypt(data))

def restore_backup(source, destination, key):
    with Path(source).open("rb") as stream:
        token = stream.read(2 * MAX_BYTES + 1)
    if len(token) > 2 * MAX_BYTES:
        raise ValueError("backup exceeds limit")
    data = Fernet(key).decrypt(token)
    if len(data) > MAX_BYTES:
        raise ValueError("database exceeds limit")
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(data)
        _check(db)
    _write_new(destination, data)
