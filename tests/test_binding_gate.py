import sqlite3
import unittest
import uuid
from ai00 import stores, dispatch, workspace_registry as w, binding_gate as g
from ai00.security import Principal

class BindingGateTests(unittest.TestCase):
    def test_twenty_and_stop(self):
        db=sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        stores.initialize(db)
        dispatch.initialize(db)
        w.initialize(db)
        g.initialize(db)
        rows=stores.bulk_create(db,"shop",20)
        principal=Principal(frozenset(s[0] for s in rows))
        stores.set_active(db,True)
        tasks=[]
        for s,_,_ in rows:
            rev=w.bind(db,s,"shopee",s,str(uuid.uuid4()))
            w.set_enabled(db,s,rev,True)
            g.remember(db,principal,s,rev)
            tasks.append({"store_id":s,"binding_revision":rev})
        dispatch.set_stopped(db,False)
        for task in tasks:
            self.assertEqual(g.run_bound_mock(db,principal,task,lambda x:x)["account"],task["store_id"])
        task=tasks[0]
        with self.assertRaises(PermissionError):
            g.run_bound_mock(db,Principal(frozenset()),task,lambda x:x)
        s,rev=task["store_id"],task["binding_revision"]
        w.set_enabled(db,s,rev,False)
        new=w.bind(db,s,"tiktok","replacement",str(uuid.uuid4()),rev)
        w.set_enabled(db,s,new,True)
        g.remember(db,principal,s,new)
        with self.assertRaises(PermissionError):
            g.run_bound_mock(db,principal,task,lambda x:x)
        self.assertEqual(db.execute("SELECT count(*) FROM binding_history WHERE workspace=?",(s,)).fetchone()[0],2)
        dispatch.set_stopped(db,True)
        with self.assertRaises(PermissionError):
            g.run_bound_mock(db,principal,{"store_id":s,"binding_revision":new},lambda x:x)
