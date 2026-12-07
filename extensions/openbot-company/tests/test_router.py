import importlib.util
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location("route",Path(__file__).resolve().parents[1]/"route.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class RouterTests(unittest.TestCase):
    def test_seo(self):
        self.assertEqual(module.route("SEO research")["primary"],"orion")
    def test_ambiguous(self):
        self.assertEqual(module.route("marketing video")["primary"],"jarvis")
    def test_unknown(self):
        self.assertTrue(module.route("something new")["needsReview"])
    def test_polish(self):
        self.assertEqual(module.route("automatyzacja webhook")["primary"],"hermes")
