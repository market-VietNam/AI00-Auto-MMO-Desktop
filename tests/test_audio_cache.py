import unittest
from ai00.security import Principal
from ai00.audio_cache import cache_key

class AudioCacheTests(unittest.TestCase):
    def test_identity(self):
        p=Principal(frozenset(["a","b"]))
        args=dict(text="Xin chao",model_digest="a"*64,voice_digest="b"*64,settings={"sample_rate":24000,"speed_percent":100})
        key=cache_key(p,"a",**args)
        self.assertEqual(key,cache_key(p,"a",**args))
        self.assertNotEqual(key,cache_key(p,"b",**args))
        for field,value in [("text","other"),("model_digest","c"*64),("voice_digest","d"*64),("settings",{"sample_rate":24000,"speed_percent":110})]:
            self.assertNotEqual(key,cache_key(p,"a",**dict(args,**{field:value})))
        with self.assertRaises(PermissionError):
            cache_key(p,"c",**args)
        with self.assertRaises(ValueError):
            cache_key(p,"a",**dict(args,model_digest="unknown"))
