import unittest
from ai00.cloud_mock import route
class CloudTests(unittest.TestCase):
    def test_routes(self):
        for local in (False,True):
            for allowed in (False,True):
                for quota in (False,True):
                    for clear in (False,True):
                        expected="review" if not clear else "local_mock" if local else "cloud_mock" if allowed and quota else "queued"
                        self.assertEqual(route(local_available=local,cloud_allowed=allowed,free_quota_verified=quota,ownership_clear=clear),expected)
