import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from ai00 import stores
import a02_queue as queue
import a03_budget as budget
from a03_gateway import mock_request, authorize_paid
from poc import build
from langgraph.checkpoint.sqlite import SqliteSaver

class IntegrationTests(unittest.TestCase):
    def test_ten_workspaces(self):
        with TemporaryDirectory() as tmp, closing(sqlite3.connect(Path(tmp)/"ledger.db")) as db, closing(sqlite3.connect(Path(tmp)/"graph.db", check_same_thread=False)) as checkpoints:
            stores.initialize(db)
            queue.initialize(db)
            budget.initialize(db)
            rows = stores.bulk_create(db,"demo",10)
            stores.set_active(db,True)
            for sid, _, active in stores.list_stores(db):
                self.assertTrue(active)
                self.assertEqual(queue.enqueue(db,sid,"research"),queue.enqueue(db,sid,"research"))
            graph = build(SqliteSaver(checkpoints))
            seen = set()
            for _ in rows:
                task = queue.claim(db)
                sid = task["store_id"]
                self.assertNotIn(sid,seen)
                seen.add(sid)
                self.assertFalse(authorize_paid(db,task,1))
                result = mock_request(task)
                self.assertEqual(result["store_id"],sid)
                self.assertEqual(result["cost_vnd"],0)
                state = graph.invoke({"task":sid},{"configurable":{"thread_id":task["task_id"]}})
                self.assertEqual(state["research"]["task"],sid)
                self.assertFalse(state["approved"])
                self.assertTrue(queue.finish(db,task,True))
            self.assertEqual(seen,{r[0] for r in rows})
            self.assertIsNone(queue.claim(db))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM reservations").fetchone()[0],0)

    def test_restart_review(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"queue.db"
            with closing(sqlite3.connect(path)) as db:
                queue.initialize(db)
                queue.enqueue(db,"s","job")
                task = queue.claim(db,100)
            with closing(sqlite3.connect(path)) as db:
                self.assertIsNone(queue.claim(db,161))
                self.assertFalse(queue.finish(db,task,True,162))
                self.assertEqual(db.execute("SELECT state FROM jobs").fetchone()[0],"review")
