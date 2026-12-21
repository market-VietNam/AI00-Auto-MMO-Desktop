import sqlite3
import unittest
import time
import uuid
from ai00 import workspace_registry as w, bound_queue as q
from threading import Event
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
                w.initialize(db)
                q.initialize(db)
                rev=w.bind(db,a,"shopee","mock-account",str(uuid.uuid4()))
                w.set_enabled(db,a,rev,True)
                q.enqueue(db,Principal(frozenset([a])),a,rev,"job")
                called=Event()
                def handler(task):
                    called.set()
                    return True
                huey=build(Path(tmp)/"huey.db",ledger,Principal(frozenset([a])),handler)
                consumer=huey.create_consumer(workers=1,worker_type="thread",periodic=False)
                consumer.start()
                try:
                    tasks=huey.read_periodic(datetime.now(timezone.utc))
                    self.assertEqual(len(tasks),1)
                    huey.enqueue(tasks[0])
                    self.assertFalse(called.wait(1.5))
                    self.assertEqual(db.execute("SELECT state FROM jobs").fetchone()[0],"queued")
                    dispatch.set_stopped(db,False)
                    huey.enqueue(huey.read_periodic(datetime.now(timezone.utc))[0])
                    self.assertTrue(called.wait(10))
                    deadline=time.monotonic()+10
                    while db.execute("SELECT state FROM jobs").fetchone()[0]!="done" and time.monotonic()<deadline:
                        time.sleep(0.05)
                    self.assertEqual(db.execute("SELECT state FROM jobs").fetchone()[0],"done")
                finally:
                    consumer.stop(graceful=True)
                    huey.storage.close()
