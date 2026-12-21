import unittest
from ai00.worker_supervisor import run_supervised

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
