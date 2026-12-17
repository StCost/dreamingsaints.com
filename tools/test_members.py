"""python -m unittest tools/test_members.py  (from the repo root, or run it in tools/)"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from members import BIO, theme_of, description_of


class Members(unittest.TestCase):
    def test_known_member(self):
        self.assertIn(BIO["stcost"], description_of({"name": "StCost", "roles": ["x"]}, "stcost"))
        self.assertEqual(theme_of("stcost"), "t-vapor")

    def test_member_without_bio_or_theme_builds(self):
        self.assertEqual(description_of({"name": "New", "roles": ["Artist", "Animator"]}, "new"), "New: Artist, Animator.")
        self.assertTrue(theme_of("new").startswith("t-"))

    def test_member_without_roles(self):
        self.assertEqual(description_of({"name": "New"}, "new"), "New.")
        self.assertEqual(description_of({"name": "New", "roles": None}, "new"), "New.")


if __name__ == "__main__":
    unittest.main()
