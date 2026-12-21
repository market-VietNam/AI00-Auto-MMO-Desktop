import unittest
from unittest.mock import patch
from types import SimpleNamespace
from ai00.free_llm import create_draft

class FreeLLMTests(unittest.TestCase):
    def test_paid_denied(self):
        with self.assertRaises(ValueError):
            create_draft({"product":"Bình nước"},"openrouter/paid")
    def test_disabled(self):
        with patch.dict("os.environ",{},clear=True):
            with self.assertRaises(PermissionError):
                create_draft({"product":"Bình nước"},"openrouter/example:free")
    def test_review(self):
        def completion(**kwargs):
            self.assertEqual(kwargs["num_retries"],0)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Tìm hiểu bình nước"))])
        with patch.dict("os.environ",{"AI00_ENABLE_FREE_LLM":"1","OPENROUTER_API_KEY":"test-only"},clear=True):
            result=create_draft({"product":"Bình nước"},"openrouter/example:free",completion)
        self.assertFalse(result["publish_allowed"])
