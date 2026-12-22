"""Focused binary discovery regression; no native tools executed."""
import unittest
from pathlib import Path
from unittest.mock import patch

from ai00.desktop_fixture import binaries


class BinaryDiscoveryTests(unittest.TestCase):
    def test_discovery(self):
        for legacy, ng, ffmpeg in [(True, True, True), (False, True, True),
                                   (False, False, True), (True, False, False)]:
            with self.subTest(legacy=legacy, ng=ng, ffmpeg=ffmpeg):
                paths = {name: name + ".exe" if present else None
                         for name, present in zip(("espeak", "espeak-ng", "ffmpeg"),
                                                  (legacy, ng, ffmpeg))}
                with patch("ai00.desktop_fixture.shutil.which", side_effect=paths.get):
                    if not (legacy or ng) or not ffmpeg:
                        with self.assertRaises(RuntimeError):
                            binaries()
                    else:
                        self.assertEqual(binaries(), {
                            "espeak": str(Path("espeak.exe" if legacy else "espeak-ng.exe").resolve()),
                            "ffmpeg": str(Path("ffmpeg.exe").resolve())})
