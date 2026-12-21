import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from cryptography.fernet import Fernet, InvalidToken
from ai00.encrypted_backup import encrypt_backup, restore_backup

class EncryptedBackupTests(unittest.TestCase):
    def test_roundtrip(self):
        with TemporaryDirectory() as tmp:
            src, enc, dst = [Path(tmp)/x for x in ("source.db","backup.enc","restored.db")]
            with closing(sqlite3.connect(src)) as db:
                db.execute("CREATE TABLE demo(value TEXT)")
                db.execute("INSERT INTO demo VALUES ('private-test-value')")
                db.commit()
            key=Fernet.generate_key()
            encrypt_backup(src,enc,key)
            self.assertNotIn(b"private-test-value",enc.read_bytes())
            restore_backup(enc,dst,key)
            with closing(sqlite3.connect(dst)) as db:
                self.assertEqual(db.execute("SELECT value FROM demo").fetchone(),("private-test-value",))
            with self.assertRaises(FileExistsError):
                restore_backup(enc,dst,key)
    def test_reject_wrong_key_and_tampering(self):
        with TemporaryDirectory() as tmp:
            src, enc, dst = [Path(tmp)/x for x in ("source.db","backup.enc","restored.db")]
            with closing(sqlite3.connect(src)) as db:
                db.execute("CREATE TABLE demo(value TEXT)")
                db.commit()
            key=Fernet.generate_key()
            encrypt_backup(src,enc,key)
            with self.assertRaises(InvalidToken):
                restore_backup(enc,dst,Fernet.generate_key())
            self.assertFalse(dst.exists())
            token=bytearray(enc.read_bytes())
            token[40]=ord("A") if token[40]!=ord("A") else ord("B")
            enc.write_bytes(token)
            with self.assertRaises(InvalidToken):
                restore_backup(enc,dst,key)
            self.assertFalse(dst.exists())
