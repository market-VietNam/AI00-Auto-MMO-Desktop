import unittest
from ai00.worker_supervisor import run_supervised

def _slow_mock(pipe, payload):
    import time
    try:
        time.sleep(5)
    finally:
        pipe.close()

class WorkerSupervisorTests(unittest.TestCase):
    def test_exit(self):
        self.assertEqual(run_supervised({"store_id":"shop"},lambda:None),{"simulated":True,"store_id":"shop"})

    def test_revoked(self):
        calls=0
        def fence():
            nonlocal calls
            calls+=1
            if calls>=2:
                raise PermissionError("revoked")
        with self.assertRaises(PermissionError):
            run_supervised({"store_id":"shop"},fence)

    def test_kill_switch_joins_real_child(self):
        import multiprocessing as mp
        import sqlite3
        from contextlib import closing
        from ai00 import dispatch
        before={p.pid for p in mp.active_children()}
        observed=[]
        exits=[]
        with closing(sqlite3.connect(":memory:")) as db:
            dispatch.initialize(db)
            dispatch.set_stopped(db,False)
            def fence():
                children=[p for p in mp.active_children() if p.pid not in before]
                if children:
                    observed.extend(p.pid for p in children)
                    dispatch.set_stopped(db,True)
                if db.execute("SELECT stopped FROM safety WHERE id=1").fetchone() != (0,):
                    raise PermissionError("kill switch")
            from unittest.mock import patch
            with patch('ai00.worker_supervisor._mock_worker', _slow_mock):
                with self.assertRaises(PermissionError):
                    run_supervised({"store_id":"shop"},fence,on_exit=lambda:exits.append(True))
            self.assertEqual(exits,[True])
            self.assertTrue(observed)
            self.assertFalse(set(observed) & {p.pid for p in mp.active_children()})
