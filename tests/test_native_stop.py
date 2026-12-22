import sys
import tempfile
import time
import unittest
from pathlib import Path
from ai00.local_media import run_local

class NativeStopTests(unittest.TestCase):
    def test_stop_kills_native_child(self):
        with tempfile.TemporaryDirectory() as temp:
            marker = Path(temp)/"late"
            deadline = time.monotonic()+0.3
            def fence():
                if time.monotonic() > deadline:
                    raise PermissionError("stopped")
            with self.assertRaises(PermissionError):
                run_local([sys.executable,"-c","import time,pathlib,sys; time.sleep(1); pathlib.Path(sys.argv[1]).touch()",str(marker)],timeout=5,fence=fence)
            time.sleep(1)
            self.assertFalse(marker.exists())
    def test_input(self):
        run_local([sys.executable,"-c","import sys; assert sys.stdin.buffer.read()==b'abc'"],input=b"abc",timeout=5)
