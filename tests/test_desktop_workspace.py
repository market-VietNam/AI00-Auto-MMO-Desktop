import json
import tempfile
import unittest
from pathlib import Path
from ai00.desktop_workspace import Workspace
from ai00.security import Principal

class DesktopWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "workspace.sqlite"
        self.ws = Workspace(self.path)
        self.a = Principal(frozenset({"fixture-a"}))
        self.b = Principal(frozenset({"fixture-b"}))
        self.shop = "fixture-a"

    def test_persistence_stop_and_recovery(self):
        token = self.ws.start(self.a, self.shop)
        other = Workspace(self.path)
        self.assertEqual(other.status(self.a, self.shop)["state"], "running")
        with self.assertRaises(PermissionError):
            other.start(self.a, self.shop)
        self.assertTrue(other.stop(self.a, self.shop))
        with self.assertRaises(PermissionError):
            self.ws.fence(self.a, self.shop, token)
        self.ws.finish(self.a, self.shop, token, {"cache_reuse": True, "video_bytes": 5}, b"video")
        self.assertEqual(other.status(self.a, self.shop)["state"], "review")
        self.assertIsNone(other.status(self.a, self.shop)["result"])
        self.assertIsNone(other.preview(self.a,self.shop))
        with self.assertRaises(PermissionError):
            other.start(self.a, self.shop)
        other.discard(self.a, self.shop)
        new = other.start(self.a, self.shop)
        with self.assertRaises(PermissionError):
            self.ws.finish(self.a, self.shop, token)
        self.assertNotEqual(new, token)
        self.assertEqual(other.status(self.b, "fixture-b")["state"], "idle")

    def test_abandoned_run_requires_explicit_discard(self):
        token = self.ws.start(self.a, self.shop)
        recovered = Workspace(self.path)
        recovered.abandon(self.a, self.shop)
        with self.assertRaises(PermissionError):
            recovered.fence(self.a, self.shop, token)
        with self.assertRaises(PermissionError):
            recovered.start(self.a, self.shop)
        recovered.discard(self.a, self.shop)
        self.assertEqual(recovered.status(self.a, self.shop)["state"], "idle")

    def test_export_scoped_and_redacted(self):
        token = self.ws.start(self.a, self.shop)
        self.ws.finish(self.a, self.shop, token, {"cache_reuse": True, "video_bytes": 5, "secret": "don't export"}, b"video")
        dest = self.path.with_suffix(".json")
        self.ws.export(self.a, self.shop, dest)
        raw = dest.read_text()
        snapshot = json.loads(raw)
        self.assertEqual(snapshot["state"], "completed")
        self.assertEqual(Workspace(self.path).preview(self.a,self.shop),b"video")
        with self.assertRaises(PermissionError):
            self.ws.preview(self.b,self.shop)
        self.assertFalse(snapshot["external_action_allowed"])
        self.assertNotIn(token, raw)
        self.assertNotIn("secret", raw)
        with self.assertRaises(FileExistsError):
            self.ws.export(self.a, self.shop, dest)
        with self.assertRaises(PermissionError):
            self.ws.export(self.b, self.shop, self.path.with_suffix(".bad"))
        self.assertFalse(self.path.with_suffix(".bad").exists())
