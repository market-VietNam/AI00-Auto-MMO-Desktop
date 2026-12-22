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

    def test_storage(self):
        import sqlite3
        from ai00 import audio_cache as c
        from contextlib import closing
        with closing(sqlite3.connect(":memory:")) as db:
            c.initialize(db)
            p=Principal(frozenset(["a","b"]))
            args=dict(text="Xin chao",model_digest="a"*64,voice_digest="b"*64,settings={"sample_rate":24000,"speed_percent":100})
            self.assertIsNone(c.get(db,p,"a",**args))
            c.put(db,p,"a",b"fixture",**args)
            c.put(db,p,"a",b"fixture",**args)
            self.assertEqual(c.get(db,p,"a",**args),b"fixture")
            self.assertIsNone(c.get(db,p,"b",**args))
            with self.assertRaises(ValueError):
                c.put(db,p,"a",b"changed",**args)
