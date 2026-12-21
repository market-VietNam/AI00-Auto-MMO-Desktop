import sqlite3
import tempfile
import unittest
import uuid
from pathlib import Path
from ai00 import stores, dispatch, workspace_registry as w, binding_gate as g, bound_queue as q
from ai00.security import Principal
from a02_queue import initialize, claim, finish

class BoundQueueTests(unittest.TestCase):
    def test_restart_and_switch(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"queue.sqlite"
            db=sqlite3.connect(path)
            try:
                for init in (stores.initialize,dispatch.initialize,w.initialize,g.initialize,initialize,q.initialize):
                    init(db)
                rows=stores.bulk_create(db,"shop",20)
                p=Principal(frozenset(r[0] for r in rows))
                stores.set_active(db,True)
                dispatch.set_stopped(db,False)
                revisions={}
                for s,_,_ in rows:
                    rev=w.bind(db,s,"shopee",s,str(uuid.uuid4()))
                    revisions[s]=rev
                    w.set_enabled(db,s,rev,True)
                    q.enqueue(db,p,s,rev,"collect")
                db.close()
                db=sqlite3.connect(path)
                seen=[]
                for _ in rows:
                    q.tick(db,p,lambda x: seen.append(x["account"]) or True)
                self.assertEqual(set(seen),set(revisions))
                self.assertEqual(len(seen),20)
                s=rows[0][0]
                rev=revisions[s]
                q.enqueue(db,p,s,rev,"running")
                task=claim(db)
                w.set_enabled(db,s,rev,False)
                with self.assertRaises(PermissionError):
                    q.switch(db,p,s,rev,"tiktok","new",str(uuid.uuid4()))
                self.assertTrue(finish(db,task,True))
                new=q.switch(db,p,s,rev,"tiktok","new",str(uuid.uuid4()))
                self.assertEqual(db.execute("SELECT count(*) FROM binding_history WHERE workspace=?",(s,)).fetchone()[0],2)
                with self.assertRaises(PermissionError):
                    q.enqueue(db,p,s,rev,"stale")
                w.set_enabled(db,s,new,True)
                q.enqueue(db,p,s,new,"collect")
                q.tick(db,p,lambda x: seen.append(x["account"]) or True)
                self.assertEqual(seen[-1],"new")
            finally:
                db.close()
