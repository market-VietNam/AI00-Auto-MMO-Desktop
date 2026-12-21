import sqlite3
import time
from datetime import datetime, timezone
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from a02_queue import initialize, enqueue
from a02_huey import build

class HueyConsumerTests(unittest.TestCase):
    def test_periodic_dispatch(self):
        with TemporaryDirectory() as tmp:
            ledger = str(Path(tmp)/"ledger.db")
            with closing(sqlite3.connect(ledger)) as db:
                initialize(db)
                enqueue(db,"demo","job")
            huey = build(str(Path(tmp)/"huey.db"),ledger,lambda task: True)
            for task in huey.read_periodic(datetime.now(timezone.utc)):
                huey.enqueue(task)
            consumer = huey.create_consumer(workers=1,worker_type="thread",periodic=False)
            consumer.start()
            try:
                deadline = time.monotonic()+15
                while time.monotonic()<deadline:
                    with closing(sqlite3.connect(ledger)) as db:
                        if db.execute("SELECT state FROM jobs").fetchone()[0]=="done":
                            break
                    time.sleep(0.1)
                else:
                    self.fail("Consumer did not complete job")
            finally:
                consumer.stop(graceful=True)
                huey.storage.close()
