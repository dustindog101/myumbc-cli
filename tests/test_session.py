"""
Unit tests for myUMBC session configuration and helpers.
"""

import os
import unittest
from pathlib import Path
from core.config import MYUMBC_BASE, SCRIPT_DIR, has_auto_login_credentials
from core.session import get_cookie_header


class TestSession(unittest.TestCase):

    def test_base_url(self):
        self.assertEqual(MYUMBC_BASE, "https://my.umbc.edu")

    def test_auto_login_credentials_check(self):
        cfg_empty = {"auto_login": {"username": "", "password": ""}}
        self.assertFalse(has_auto_login_credentials(cfg_empty))

        cfg_valid = {"auto_login": {"username": "testuser", "password": "secretpassword"}}
        self.assertTrue(has_auto_login_credentials(cfg_valid))

    def test_cookie_header_extraction(self):
        hdr = get_cookie_header()
        self.assertIsInstance(hdr, str)


if __name__ == "__main__":
    unittest.main()
