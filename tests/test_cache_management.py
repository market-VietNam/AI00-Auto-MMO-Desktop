import sqlite3, unittest
from contextlib import closing
from ai00 import audio_cache
from ai00.security import Principal

class CacheManagementTests(unittest.TestCase):
    def test_cleanup(self):
        with closing(sqlite3.connect(":memory:")) as db:
            audio_cache.initialize(db)
            p=Principal(frozenset(["a","b"]))
            identity=dict(text="fixture",model_digest="a"*64,voice_digest="b"*64,settings=dict(sample_rate=24000,speed_percent=100))
            audio_cache.put(db,p,"a",b"abc",**identity)
            audio_cache.put(db,p,"b",b"de",**identity)
            self.assertEqual(audio_cache.usage(db,p,"a"),dict(entries=1,payload_bytes=3))
            with self.assertRaises(PermissionError):
                audio_cache.clear(db,Principal(frozenset(["a"])),"b")
            self.assertEqual(audio_cache.clear(db,p,"a"),1)
            self.assertEqual(audio_cache.usage(db,p,"a"),dict(entries=0,payload_bytes=0))
            self.assertEqual(audio_cache.get(db,p,"b",**identity),b"de")
