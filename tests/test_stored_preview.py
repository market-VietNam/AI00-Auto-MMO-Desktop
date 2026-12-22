import unittest
import sqlite3
import uuid
from unittest.mock import patch
from ai00 import platform_policy_store as store, workspace_registry as registry
from ai00.offline_pipeline import preview
from ai00.security import Principal

class StoredPreviewTest(unittest.TestCase):
    def test_fail_closed(self):
        with sqlite3.connect(':memory:') as db:
            registry.initialize(db)
            store.initialize(db)
            p = Principal(frozenset({'a'}))
            rev = registry.bind(db, 'a', 'mock', 'account', str(uuid.uuid4()))
            limits = dict(width=1080, height=1920, max_duration_ms=1000, max_title_chars=10)
            meta = dict(width=1080, height=1920, duration_ms=1000, title='long title beyond limit', disclosure='Affiliate')
            args = dict(scenario={}, statement=[], identity={}, local_synth=None, binding_revision=rev, content_package=dict(metadata=meta))
            with patch('ai00.offline_pipeline.synthesize') as tts:
                with self.assertRaises(PermissionError):
                    preview(db,p,'a',**args)
                store.install(db,p,'a',rev,limits)
                with self.assertRaises(PermissionError):
                    preview(db,p,'a',**args,platform_policy=dict(store.load(db,p,'a',rev),max_title_chars=100))
                with self.assertRaises(ValueError):
                    preview(db,p,'a',**args)
                tts.assert_not_called()
