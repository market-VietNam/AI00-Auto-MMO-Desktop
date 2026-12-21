import unittest
from ai00.platform_mock import Registry, MockAdapter

class PlatformMockTests(unittest.TestCase):
    def setUp(self):
        self.registry = Registry()
        for name in ("shopee", "tiktok", "future"):
            self.registry.register(name, MockAdapter())
    def test_twenty_workspaces(self):
        bindings = [self.registry.bind(str(i), "shopee" if i%2 else "tiktok", str(i)) for i in range(20)]
        self.assertEqual(len(self.registry.bindings), 20)
        for b in bindings:
            self.assertEqual(self.registry.collect(b)["account"], b.workspace)
    def test_replace_platform(self):
        old = self.registry.bind("one", "shopee", "old")
        new = self.registry.bind("one", "future", "new")
        with self.assertRaises(PermissionError):
            self.registry.collect(old)
        self.assertEqual(self.registry.collect(new)["account"], "new")
    def test_rotate_revision(self):
        old = self.registry.bind("one", "shopee", "same")
        new = self.registry.bind("one", "shopee", "same")
        self.assertNotEqual(old.revision, new.revision)
        with self.assertRaises(PermissionError):
            self.registry.collect(old)
    def test_disable(self):
        b = self.registry.bind("one", "tiktok", "one")
        self.registry.disable("one")
        with self.assertRaises(PermissionError):
            self.registry.collect(b)
    def test_unknown_platform(self):
        with self.assertRaises(ValueError):
            self.registry.bind("one", "unknown", "one")
