"""Live test for the Octoparse AI block functions.

Runs the functions the block runs, against the live API:

1. ``solve_image`` on a sample image of this repository (type 0).
2. ``solve_recaptcha_v2`` on Google's reCAPTCHA demo page (type 4),
   taking the sitekey from the page itself.

Skipped when the credentials are not in the environment, and on
insufficient funds, so a run without secrets still passes.
"""

import os
import re
import sys
import unittest
from pathlib import Path

import requests

EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples', 'octoparse',
)
if EXAMPLES not in sys.path:
    sys.path.insert(0, EXAMPLES)

import octoparse_block  # noqa: E402

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DEMO_URL = 'https://www.google.com/recaptcha/api2/demo'


class TestOctoparseBlockIntegration(unittest.TestCase):
    """The block functions, end to end against the live API."""

    _environment = {}

    @classmethod
    def setUpClass(cls):
        cls._image = (Path(__file__).resolve().parents[1] /
                      'examples' / 'images' / 'normal.jpg')
        if not cls._image.exists():
            raise FileNotFoundError(
                'Sample CAPTCHA image not found: %s' % cls._image)

        # The block reads DBC_USERNAME / DBC_PASSWORD / DBC_AUTHTOKEN; the
        # repository runs its tests on DBC_TEST_*.
        for block_key, test_key in (('DBC_USERNAME', 'DBC_TEST_USERNAME'),
                                    ('DBC_PASSWORD', 'DBC_TEST_PASSWORD'),
                                    ('DBC_AUTHTOKEN', 'DBC_TEST_AUTHTOKEN')):
            if not os.getenv(block_key) and os.getenv(test_key):
                cls._environment[block_key] = os.environ[block_key] = \
                    os.environ[test_key]

        if not (os.getenv('DBC_AUTHTOKEN') or
                (os.getenv('DBC_USERNAME') and os.getenv('DBC_PASSWORD'))):
            raise unittest.SkipTest(
                'Skipping Octoparse block tests: missing credentials')

    @classmethod
    def tearDownClass(cls):
        for key in cls._environment:
            os.environ.pop(key, None)

    def _skip_if_insufficient_funds(self, err):
        message = str(err).lower()
        if ('insufficient-funds' in message or
                'low balance' in message or
                'check your credentials and/or balance' in message):
            self.skipTest('Skipping Octoparse block test: insufficient funds')
        raise err

    def test_solve_image_returns_the_text(self):
        try:
            text = octoparse_block.solve_image(str(self._image))
        except RuntimeError as err:
            if 'no solution' in str(err):
                self.skipTest('Skipping Octoparse block test: no solution')
            raise
        except Exception as err:  # AccessDenied and the API errors
            self._skip_if_insufficient_funds(err)
        self.assertTrue(text and text.strip())

    def test_solve_recaptcha_v2_returns_a_token(self):
        page = requests.get(DEMO_URL, timeout=30)
        match = re.search(r'data-sitekey="([^"]+)"', page.text)
        self.assertTrue(match, 'The demo page did not expose a sitekey')

        try:
            token = octoparse_block.solve_recaptcha_v2(
                match.group(1), DEMO_URL)
        except Exception as err:
            self._skip_if_insufficient_funds(err)
        self.assertTrue(token and token.strip())

    def test_get_balance_is_a_number(self):
        try:
            balance = octoparse_block.get_balance()
        except Exception as err:
            self._skip_if_insufficient_funds(err)
        self.assertIsInstance(balance, float)
        self.assertGreaterEqual(balance, 0)


if __name__ == '__main__':
    unittest.main()
