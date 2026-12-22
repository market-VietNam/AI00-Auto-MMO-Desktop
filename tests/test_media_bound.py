import sqlite3
import unittest
import uuid
import shutil
from contextlib import closing
from ai00 import audio_cache, profit_ledger, workspace_registry, platform_policy_store
from ai00.media_preview import generate
from ai00.security import Principal

class MediaBoundTest(unittest.TestCase):
    @unittest.skipUnless((shutil.which('espeak') or shutil.which('espeak-ng')) and shutil.which('ffmpeg'), 'local binaries required')
    def test_native_bound_media(self):
        with closing(sqlite3.connect(':memory:')) as db:
            for module in (audio_cache, profit_ledger, workspace_registry, platform_policy_store):
                module.initialize(db)
            p = Principal(frozenset({'a'}))
            rev = workspace_registry.bind(db, 'a', 'mock', 'account-a', str(uuid.uuid4()))
            scope = dict(workspace='a', revision=rev, platform='mock', account='account-a')
            platform_policy_store.install(db,p,'a',rev,dict(width=1080,height=1920,max_duration_ms=60000,max_title_chars=80))
            meta = dict(width=1080,height=1920,duration_ms=1000,title='Water',description='Bottle',hook='Look',cta='See',keywords=['water'],disclosure='Ti\u1ebfp th\u1ecb li\u00ean k\u1ebft',affiliate_url='https://shop.example/item?aff=a')
            profit_ledger.record(db,p,"a","r","received",100)
            args = dict(scenario=dict(commission_vnd=100,conversion_bps=100,cancellation_bps=0,qualified_clicks=10,cost_vnd=0),statement=[dict(event_id='r',kind='received',amount=100)],identity=dict(text='Xin chao',model_digest='a'*64,voice_digest='b'*64,settings=dict(sample_rate=24000,speed_percent=100)),espeak=(shutil.which('espeak') or shutil.which('espeak-ng')),ffmpeg=shutil.which('ffmpeg'),binding_revision=rev,affiliate_policy=dict(scope,allowed_hosts=['shop.example'],tracking_key='aff',expected_id='a'))
            with self.assertRaises(ValueError):
                generate(db,p,'a',**args,content_package=dict(evidence={'source_verified':True},metadata=dict(meta,width=1)))
            self.assertEqual(audio_cache.usage(db,p,'a')['entries'],0)
            result = generate(db,p,'a',**args,content_package=dict(evidence={'source_verified':True},metadata=meta))
            self.assertTrue(result['platform_packaging']['metadata_valid'])
            self.assertTrue(result['content_quality']['affiliate']['structure_valid'])
            self.assertIs(result['external_action_allowed'],False)
            self.assertEqual(result['video'][4:8],b'ftyp')
