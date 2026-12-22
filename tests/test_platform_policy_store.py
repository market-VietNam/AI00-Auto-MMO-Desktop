import sqlite3
import tempfile
import unittest
import uuid
from pathlib import Path
from ai00 import platform_policy_store as store, workspace_registry as registry
from ai00.security import Principal

class PolicyStoreTest(unittest.TestCase):
    def test_persist_isolate_and_revoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'policy.db'
            a, b = Principal(frozenset({'a'})), Principal(frozenset({'b'}))
            limits = dict(width=1080,height=1920,max_duration_ms=60000,max_title_chars=80)
            ref = str(uuid.uuid4())
            db = sqlite3.connect(path)
            registry.initialize(db)
            store.initialize(db)
            ra = registry.bind(db,'a','mock','account-a',ref)
            rb = registry.bind(db,'b','mock','account-b',ref)
            store.install(db,a,'a',ra,limits)
            store.install(db,b,'b',rb,dict(limits,max_title_chars=40))
            with self.assertRaises(sqlite3.IntegrityError):
                store.install(db,a,'a',ra,dict(limits,max_title_chars=999))
            db.close()
            db = sqlite3.connect(path)
            try:
                self.assertEqual(store.load(db,a,'a',ra)['max_title_chars'],80)
                self.assertEqual(store.load(db,b,'b',rb)['max_title_chars'],40)
                with self.assertRaises(PermissionError):
                    store.load(db,a,'b',rb)
                with self.assertRaises(PermissionError):
                    store.install(db,a,'b',rb,limits)
                new = registry.bind(db,'a','mock','account-new',ref,ra)
                for rev in (ra,new):
                    with self.assertRaises(PermissionError):
                        store.load(db,a,'a',rev)
                with self.assertRaises(PermissionError):
                    store.install(db,a,'a',ra,limits)
                with self.assertRaises(ValueError):
                    store.install(db,a,'a',new,dict(limits,width=True))
                store.install(db,a,'a',new,limits)
                self.assertEqual(store.load(db,a,'a',new)['account'],'account-new')
                self.assertEqual(store.load(db,b,'b',rb)['account'],'account-b')
            finally:
                db.close()
