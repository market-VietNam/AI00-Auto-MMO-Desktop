import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

class PortableTests(unittest.TestCase):
    def test_source_package(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for name in ("one.zip","two.zip"):
                subprocess.run([sys.executable,str(root/"scripts/package_portable.py"),str(tmp/name)],check=True,capture_output=True)
            self.assertEqual(hashlib.sha256((tmp/"one.zip").read_bytes()).digest(),hashlib.sha256((tmp/"two.zip").read_bytes()).digest())
            with zipfile.ZipFile(tmp/"one.zip") as archive:
                self.assertIsNone(archive.testzip())
                self.assertSetEqual(set(archive.namelist()),{f"src/ai00/{p.name}" for p in (root/"src/ai00").glob("*.py")}|{"modules/manifest.json","mobile/index.html","mobile/manifest.json","mobile/sw.js","mobile/status.js","start-offline.cmd","README.txt"})
                archive.extractall(tmp/"unpacked")
            env=dict(os.environ,PYTHONPATH=str(tmp/"unpacked/src"))
            subprocess.run([sys.executable,"-m","ai00.desktop_fixture","--help"],cwd=tmp/"unpacked",env=env,check=True,capture_output=True)
            if sys.platform == "win32":
                subprocess.run(["cmd","/c","start-offline.cmd","--help"],cwd=tmp/"unpacked",check=True,capture_output=True)
