import unittest

from app import response


class QuoteTest(unittest.TestCase):
    def test_shipping(self):
        for kg, price in [(1, 230), (2, 260), (50, 1700)]:
            with self.subTest(kg=kg):
                self.assertEqual(response(f"/quote?kg={kg}", "30", "v1"),
                                 (200, {"cost_rub": price, "release": "v1"}))

    def test_invalid_weight(self):
        for query in ["", "kg=0", "kg=51", "kg=1.5", "kg=-1", "kg=2&kg=3", "kg=a"]:
            with self.subTest(query=query):
                self.assertEqual(response("/quote?" + query, "30", "v1")[0], 400)

    def test_health_is_independent_of_tariff(self):
        self.assertEqual(response("/healthz", "offline", "v2")[0], 200)
        self.assertEqual(response("/quote?kg=2", "offline", "v2")[0], 503)

    def test_unknown_route(self):
        self.assertEqual(response("/admin", "30", "v1")[0], 404)
