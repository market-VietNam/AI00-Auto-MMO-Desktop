import sqlite3
import unittest
import time
from datetime import datetime, timezone
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from ai00 import stores, dispatch
from ai00.security import Principal
from ai00.safe_consumer import build
import a02_queue

class SafeConsumerTests(unittest.TestCase):
    def test_consumer_gate(self):
        with TemporaryDirectory() as tmp:
            ledger=Path(tmp)/"ledger.db"
            with closing(sqlite3.connect(ledger)) as db:
                stores.initialize(db)
                a=stores.bulk_create(db,"demo",1)[0][0]
                stores.set_active(db,True)
                dispatch.initialize(db)
                a02_queue.initialize(db)
                a02_queue.enqueue(db,a,"job")
                huey=build(Path(tmp)/"huey.db",ledger,Principal(frozenset([a])),lambda task:True)
                consumer=huey.create_consumer(workers=1,worker_type="thread",periodic=False)
                consumer.start()
                try:
                    tasks=huey.read_periodic(datetime.now(timezone.utc))
                    self.assertEqual(len(tasks),1)
                    result=huey.enqueue(tasks[0])
                    result.get(blocking=True,timeout=10)
                    self.assertEqual(db.execute("SELECT state FROM jobs").fetchone()[0],"queued")
                    dispatch.set_stopped(db,False)
                    huey.enqueue(huey.read_periodic(datetime.now(timezone.utc))[0]).get(blocking=True,timeout=10)
                    self.assertEqual(db.execute("SELECT state FROM jobs").fetchone()[0],"done")
                finally:
                    consumer.stop(graceful=True)
                    huey.storage.close()
