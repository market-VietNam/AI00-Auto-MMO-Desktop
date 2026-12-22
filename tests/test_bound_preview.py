import io
import sqlite3
import unittest
import uuid
import wave
from contextlib import closing
from ai00 import audio_cache, profit_ledger, workspace_registry, platform_policy_store
from ai00.offline_pipeline import preview
from ai00.security import Principal


class BoundPreviewTest(unittest.TestCase):
    def test_bound_chain(self):
        calls = []
        def local(text, settings):
            calls.append(text)
            out = io.BytesIO()
            with wave.open(out, 'wb') as wav:
                wav.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
                wav.writeframes(bytes(480))
            return out.getvalue()
        with closing(sqlite3.connect(':memory:')) as db:
            for module in (audio_cache, profit_ledger, workspace_registry, platform_policy_store):
                module.initialize(db)
            p = Principal(frozenset({'a'}))
            revision = workspace_registry.bind(db, 'a', 'mock', 'account-a', str(uuid.uuid4()))
            scope = dict(workspace='a', revision=revision, platform='mock', account='account-a')
            policy = dict(scope, width=1080, height=1920, max_duration_ms=60000, max_title_chars=80)
            platform_policy_store.install(db, p, 'a', revision, {k: policy[k] for k in platform_policy_store.KEYS})
            metadata = dict(width=1080, height=1920, duration_ms=1000, title='Water', description='Bottle', hook='Look', cta='See', keywords=['water'], disclosure='Ti\u1ebfp th\u1ecb li\u00ean k\u1ebft', affiliate_url='https://shop.example/item?aff=a')
            profit_ledger.record(db, p, 'a', 'r', 'received', 100)
            args = dict(scenario=dict(commission_vnd=100, conversion_bps=100, cancellation_bps=0, qualified_clicks=10, cost_vnd=0), statement=[dict(event_id='r', kind='received', amount=100)], identity=dict(text='Water bottle', model_digest='a'*64, voice_digest='b'*64, settings=dict(sample_rate=24000, speed_percent=100)), local_synth=local, content_package=dict(evidence={'source_verified': True}, metadata=metadata), affiliate_policy=dict(scope, allowed_hosts=['shop.example'], tracking_key='aff', expected_id='a'), binding_revision=revision, platform_metadata=metadata, platform_policy=policy)
            for key in scope:
                with self.subTest(key=key), self.assertRaises(PermissionError):
                    preview(db, p, 'a', **dict(args, platform_policy=dict(policy, **{key:'wrong'})))
            with self.assertRaises(PermissionError):
                preview(db, p, 'a', **dict(args, binding_revision='stale'))
            with self.assertRaises(ValueError):
                preview(db, p, 'a', **dict(args, platform_metadata=dict(metadata, title='Other')))
            self.assertEqual(calls, [])
            self.assertEqual(audio_cache.usage(db, p, 'a')['entries'], 0)
            result = preview(db, p, 'a', **args)
            self.assertTrue(result['platform_packaging']['metadata_valid'])
            self.assertTrue(result['content_quality']['affiliate']['structure_valid'])
            self.assertEqual(result['content_quality']['flags'], [])
            self.assertIs(result['content_quality']['publish_allowed'], False)
            self.assertIs(result['external_action_allowed'], False)
            self.assertIsNone(result['review']['actual']['net_vnd'])
            self.assertEqual(result['reconciliation']['fixture_net_vnd'], 100)
            self.assertEqual(len(calls), 1)
            self.assertEqual(audio_cache.usage(db, p, 'a')['entries'], 1)
            with wave.open(io.BytesIO(result['audio']), 'rb') as wav:
                self.assertEqual(wav.getnframes(), 240)
