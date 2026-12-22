import sqlite3, tempfile, unittest, uuid
from pathlib import Path
from ai00 import workspace_registry as registry, profit_ledger as ledger
from ai00.security import Principal
from ai00.reconciliation import compare_transactions

class RestartTest(unittest.TestCase):
    def test_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'state.db'
            a = Principal(frozenset({'a'}))
            b = Principal(frozenset({'b'}))
            ref = str(uuid.uuid4())
            db = sqlite3.connect(path)
            registry.initialize(db)
            ledger.initialize(db)
            old = registry.bind(db, 'a', 'fixture', 'account-a', ref)
            new = registry.bind(db, 'a', 'fixture', 'account-a2', ref, old)
            registry.bind(db, 'b', 'fixture', 'account-b', ref)
            ledger.record(db, a, 'a', 'same', 'received', 100)
            ledger.record(db, b, 'b', 'same', 'received', 900)
            db.close()
            db = sqlite3.connect(path)
            try:
                with self.assertRaises(PermissionError):
                    registry.read(db, 'a', old)
                self.assertEqual(registry.read(db, 'a', new)[1], 'account-a2')
                with self.assertRaises(PermissionError):
                    compare_transactions(db, a, 'b', [{'event_id':'same','kind':'received','amount':900}])
                for principal, shop, amount in [(a,'a',100),(b,'b',900)]:
                    result = compare_transactions(db, principal, shop, [{'event_id':'same','kind':'received','amount':amount}])
                    self.assertTrue(result['matched'])
                    self.assertEqual(result['fixture_net_vnd'], amount)
                    self.assertIs(result['verified'], False)
                    self.assertIs(result['external_action_allowed'], False)
            finally:
                db.close()
