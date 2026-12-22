import unittest
from ai00.channel_review import prepare, CHANNELS, checks
from ai00.desktop_fixture import SCENARIO, measure
from ai00.platform_packaging import validate


class ChannelReview(unittest.TestCase):
    def test_profiles(self):
        a, b = [prepare(shop, SCENARIO) for shop in CHANNELS]
        for field in ("channel", "host", "account", "script"):
            self.assertNotEqual(a[field], b[field])
        for plan in (a, b):
            self.assertTrue(plan["host"].endswith(".example"))
            self.assertFalse(plan["estimate"]["external_action_allowed"])
        with self.assertRaises(KeyError):
            prepare("live", SCENARIO)

    def test_budget(self):
        for value in (10001, None):
            with self.assertRaises(PermissionError):
                prepare("fixture-a", dict(SCENARIO, cost_vnd=value))

    def test_probe(self):
        streams = [dict(codec_name="aac"), dict(codec_name="h264", width=1080, height=1920)]
        info = dict(streams=streams, format=dict(duration="60.0001"))
        meta = prepare("fixture-b", SCENARIO)["metadata"]
        meta.update(measure(info))
        policy = dict(width=1080, height=1920, max_title_chars=80, max_duration_ms=60000)
        self.assertEqual(validate(meta, policy)["errors"], ["duration_ms"])
        streams.pop()
        with self.assertRaises(ValueError):
            measure(info)

    def test_authority(self):
        with self.assertRaises(PermissionError):
            checks(dict(content_quality={}, review=dict(actual={}), external_action_allowed=True))
