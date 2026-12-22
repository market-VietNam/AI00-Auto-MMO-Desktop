import io, sqlite3, unittest, wave
from contextlib import closing
from ai00.security import Principal
from ai00 import audio_cache, profit_ledger
from ai00.offline_pipeline import preview

class OfflinePipelineTests(unittest.TestCase):
    def test_preview(self):
        p=Principal(frozenset(["a"]))
        calls=[]
        def local(text,settings):
            calls.append(text)
            out=io.BytesIO()
            with wave.open(out,"wb") as w:
                w.setparams((1,2,24000,0,"NONE","not compressed"))
                w.writeframes(bytes(480))
            return out.getvalue()
        with closing(sqlite3.connect(":memory:")) as db:
            audio_cache.initialize(db)
            profit_ledger.initialize(db)
            profit_ledger.record(db,p,"a","r","received",100)
            profit_ledger.record(db,p,"a","c","cost",20)
            args=dict(scenario=dict(commission_vnd=15000,conversion_bps=200,cancellation_bps=2000,qualified_clicks=100,cost_vnd=10000),statement=[dict(event_id="r",kind="received",amount=100),dict(event_id="c",kind="cost",amount=20)],identity=dict(text="Xin chao",model_digest="a"*64,voice_digest="b"*64,settings=dict(sample_rate=24000,speed_percent=100)),local_synth=local)
            first=preview(db,p,"a",**args)
            second=preview(db,p,"a",**args)
            self.assertFalse(first["cache_hit"])
            self.assertTrue(second["cache_hit"])
            self.assertEqual(len(calls),1)
            self.assertEqual(second["reconciliation"]["fixture_net_vnd"],80)
            self.assertIsNone(second["review"]["actual"]["net_vnd"])
            self.assertFalse(second["external_action_allowed"])
            self.assertEqual(second["status"],"pending_human")


            from ai00.workspace_registry import initialize, bind
            import uuid
            initialize(db)
            revision=bind(db,"a","mock","account-a",str(uuid.uuid4()))
            from ai00 import platform_policy_store
            platform_policy_store.initialize(db)
            platform_policy_store.install(db, p, "a", revision, dict(
                width=1080, height=1920, max_duration_ms=60000, max_title_chars=80))
            policy=dict(workspace="a",revision=revision,platform="mock",account="account-a",
                        allowed_hosts=["shop.example"],tracking_key="aff",expected_id="a")
            metadata=dict(width=1080,height=1920,duration_ms=3000,title="Water",description="Water bottle",hook="Look",cta="See",
                          keywords=["water"],disclosure="Tiếp thị liên kết",
                          affiliate_url="https://shop.example/item?aff=a")
            package=dict(evidence={"source_verified":True},metadata=metadata)
            bound=dict(args,content_package=package,affiliate_policy=policy,binding_revision=revision)
            result=preview(db,p,"a",**bound)
            self.assertTrue(result["content_quality"]["affiliate"]["structure_valid"])
            self.assertFalse(result["content_quality"]["publish_allowed"])
            self.assertFalse(result["external_action_allowed"])
            with self.assertRaises(PermissionError):
                preview(db,p,"a",**dict(bound,binding_revision="stale"))
            self.assertEqual(len(calls),1)
