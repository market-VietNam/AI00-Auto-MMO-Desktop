import importlib
import sqlite3
import sys
import types
import unittest
from unittest.mock import patch, Mock
from ai00.security import Principal
from ai00 import profit_ledger

class PreviewPackagingTest(unittest.TestCase):
    def test_optional_gate(self):
        review = Mock(return_value={})
        synthesize = Mock(return_value=(b'fixture', False))
        with patch.dict(sys.modules, {'ai00.mvp_review': types.SimpleNamespace(review=review), 'ai00.cached_tts': types.SimpleNamespace(synthesize=synthesize)}):
            sys.modules.pop('ai00.offline_pipeline', None)
            try:
                preview = importlib.import_module('ai00.offline_pipeline').preview
                with sqlite3.connect(':memory:') as db:
                    p = Principal(frozenset({'a'}))
                    profit_ledger.initialize(db)
                    profit_ledger.record(db,p,'a','r','received',100)
                    args = dict(scenario={}, statement=[dict(event_id='r',kind='received',amount=100)], identity={}, local_synth=None)
                    policy = dict(width=1080,height=1920,max_duration_ms=60000,max_title_chars=80)
                    metadata = dict(width=1080,height=1920,duration_ms=1000,title='Demo',disclosure='Affiliate')
                    for extra in [dict(platform_metadata=metadata),dict(platform_policy=policy),dict(platform_metadata=dict(metadata,width=1),platform_policy=policy)]:
                        with self.subTest(extra=extra), self.assertRaises(ValueError):
                            preview(db,p,'a',**args,**extra)
                    with self.assertRaises(PermissionError):
                        preview(db,p,'b',**args,platform_metadata=metadata,platform_policy=policy)
                    synthesize.assert_not_called()
                    review.assert_not_called()
                    result = preview(db,p,'a',**args,platform_metadata=metadata,platform_policy=policy)
                    self.assertTrue(result['platform_packaging']['metadata_valid'])
                    self.assertIs(result['platform_packaging']['publish_allowed'],False)
                    self.assertIs(result['external_action_allowed'],False)
                    self.assertEqual(result['reconciliation']['fixture_net_vnd'],100)
                    legacy = preview(db,p,'a',**args)
                    self.assertNotIn('platform_packaging',legacy)
                    self.assertIs(legacy['external_action_allowed'],False)
                    self.assertEqual(synthesize.call_count,2)
            finally:
                sys.modules.pop('ai00.offline_pipeline', None)
