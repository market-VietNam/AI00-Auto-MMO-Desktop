import io, sqlite3, unittest, wave
from contextlib import closing
from ai00.security import Principal
from ai00.audio_cache import initialize
from ai00.cached_tts import synthesize

class CachedTTSTests(unittest.TestCase):
    def test_reuse(self):
        calls=[]
        def local(text,settings):
            calls.append(text)
            out=io.BytesIO()
            with wave.open(out,"wb") as w:
                w.setparams((1,2,settings["sample_rate"],0,"NONE","not compressed"))
                w.writeframes(b"\x00\x00"*240)
            return out.getvalue()
        p=Principal(frozenset(["a","b"]))
        identity=dict(text="Xin chao",model_digest="a"*64,voice_digest="b"*64,settings=dict(sample_rate=24000,speed_percent=100))
        with closing(sqlite3.connect(":memory:")) as db:
            initialize(db)
            def run(shop="a",ident=identity):
                return synthesize(db,p,shop,identity=ident,local_synth=local)
            audio,hit=run()
            self.assertFalse(hit)
            self.assertEqual(run(),(audio,True))
            self.assertFalse(run("b")[1])
            self.assertFalse(run(ident=dict(identity,model_digest="c"*64))[1])
            self.assertEqual(len(calls),3)
