import sqlite3
import unittest
from contextlib import closing
from ai00 import stores, dispatch
from ai00.security import Principal
from ai00.scheduler_gate import tick
import a02_queue

class SchedulerGateTests(unittest.TestCase):
    def test_stop_and_resume(self):
        with closing(sqlite3.connect(":memory:")) as db:
            stores.initialize(db)
            a=stores.bulk_create(db,"demo",1)[0][0]
            stores.set_active(db,True)
            dispatch.initialize(db)
            a02_queue.initialize(db)
            a02_queue.enqueue(db,a,"job")
            p=Principal(frozenset([a]))
            self.assertIsNone(tick(db,p,lambda task:True))
            self.assertEqual(db.execute("SELECT state FROM jobs").fetchone()[0],"queued")
            dispatch.set_stopped(db,False)
            from ai00 import bound_queue
            bound_queue.initialize(db)
            with self.assertRaises(PermissionError):
                tick(db,p,lambda task:self.fail("legacy dispatch"))

