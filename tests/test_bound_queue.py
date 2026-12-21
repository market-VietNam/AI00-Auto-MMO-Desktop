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

    def test_review_and_competing_switch(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"race.sqlite"
            a=sqlite3.connect(path)
            b=sqlite3.connect(path)
            try:
                for init in (stores.initialize,dispatch.initialize,w.initialize,g.initialize,initialize,q.initialize):
                    init(a)
                s=stores.bulk_create(a,"shop",1)[0][0]
                p=Principal(frozenset([s]))
                rev=w.bind(a,s,"shopee","old",str(uuid.uuid4()))
                w.set_enabled(a,s,rev,True)
                job=q.enqueue(a,p,s,rev,"collect")
                claim(a,now=1)
                claim(b,now=62)
                w.set_enabled(a,s,rev,False)
                with self.assertRaises(PermissionError):
                    q.switch(b,p,s,rev,"tiktok","new",str(uuid.uuid4()))
                with self.assertRaises(PermissionError):
                    q.resolve_review(b,Principal(frozenset()),s,job,"mock_worker_stopped")
                q.resolve_review(b,p,s,job,"mock_worker_stopped")
                self.assertEqual(b.execute("SELECT reason FROM review_log WHERE job_id=?",(job,)).fetchone()[0],"mock_worker_stopped")
                new=q.switch(a,p,s,rev,"tiktok","new",str(uuid.uuid4()))
                with self.assertRaises(PermissionError):
                    q.switch(b,p,s,rev,"shopee","wrong",str(uuid.uuid4()))
                self.assertEqual(w.read(b,s,new)[1],"new")
                self.assertEqual(b.execute("SELECT state FROM jobs WHERE id=?",(job,)).fetchone()[0],"failed")
            finally:
                a.close()
                b.close()

    def test_concurrent_enqueue_twenty(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"stress.sqlite"
            db=sqlite3.connect(path)
            try:
                for init in (stores.initialize,dispatch.initialize,w.initialize,g.initialize,initialize,q.initialize):
                    init(db)
                rows=stores.bulk_create(db,"shop",20)
                p=Principal(frozenset(r[0] for r in rows))
                bindings=[]
                for s,_,_ in rows:
                    rev=w.bind(db,s,"shopee",s,str(uuid.uuid4()))
                    w.set_enabled(db,s,rev,True)
                    bindings.append((s,rev))
                barrier=Barrier(20)
                def submit(pair):
                    s,rev=pair
                    conn=sqlite3.connect(path,timeout=20)
                    try:
                        barrier.wait(timeout=20)
                        return [q.enqueue(conn,p,s,rev,str(i)) for i in range(10)] + [q.enqueue(conn,p,s,rev,"0")]
                    finally:
                        conn.close()
                with ThreadPoolExecutor(max_workers=20) as pool:
                    results=list(pool.map(submit,bindings))
                self.assertTrue(all(r[0]==r[-1] for r in results))
                self.assertEqual(db.execute("SELECT count(*) FROM jobs").fetchone()[0],200)
                self.assertEqual(db.execute("SELECT count(*) FROM job_bindings").fetchone()[0],200)
            finally:
                db.close()

    def test_restart_blocks_uncertain_worker(self):
        from unittest.mock import patch
        from contextlib import closing
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"recovery.sqlite"
            with closing(sqlite3.connect(path)) as db:
                for init in (stores.initialize,dispatch.initialize,w.initialize,g.initialize,initialize,q.initialize):
                    init(db)
                s=stores.bulk_create(db,"shop",1)[0][0]
                p=Principal(frozenset([s]))
                stores.set_active(db,True)
                dispatch.set_stopped(db,False)
                rev=w.bind(db,s,"shopee","old",str(uuid.uuid4()))
                w.set_enabled(db,s,rev,True)
                job=q.enqueue(db,p,s,rev,"collect")
                def interrupt(payload,fence,**kwargs):
                    dispatch.set_stopped(db,True)
                    fence()
                with patch.object(q,"run_supervised",side_effect=interrupt):
                    with self.assertRaises(PermissionError):
                        q.tick(db,p,lambda _:self.fail("revoked callback"))
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("SELECT state FROM worker_attempts WHERE job_id=?",(job,)).fetchone(),("uncertain",))
                dispatch.set_stopped(db,False)
                self.assertIsNone(q.tick(db,p,lambda _:self.fail("replayed")))
                w.set_enabled(db,s,rev,False)
                with self.assertRaises(PermissionError):
                    q.switch(db,p,s,rev,"tiktok","new",str(uuid.uuid4()))
                with self.assertRaises(PermissionError):
                    q.resolve_review(db,p,s,job,"mock_worker_stopped")
