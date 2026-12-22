import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from ai00 import audio_cache
from ai00.security import Principal

class CacheRestartTests(unittest.TestCase):
    def test_restart(self):
        identity=dict(text="fixture",model_digest="a"*64,voice_digest="b"*64,settings=dict(sample_rate=24000,speed_percent=100))
        p=Principal(frozenset(["a","b"]))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"cache.sqlite3"
            with closing(sqlite3.connect(path)) as db:
                audio_cache.initialize(db)
                audio_cache.put(db,p,"a",b"fixture",**identity)
            with closing(sqlite3.connect(path)) as db:
                audio_cache.initialize(db)
                self.assertEqual(audio_cache.get(db,p,"a",**identity),b"fixture")
                self.assertIsNone(audio_cache.get(db,p,"b",**identity))
