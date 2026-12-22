"""Existing baseline tests; preserve these during the pilot."""
import unittest
from transfer_policy import display_status


class DisplayStatusTests(unittest.TestCase):
    def test_success(self):
        self.assertEqual("success", display_status(True))

    def test_failure(self):
        self.assertEqual("failure", display_status(False))


if __name__ == "__main__":
    unittest.main()
