"""Live test for the Crawlee example.

Runs the real crawler against the live API in a temporary directory and
checks that it pushed a verified result without printing a token. The
unit tests in test_crawlee_solver.py need no network; this one skips
itself when Crawlee or the credentials are missing.
"""

import asyncio
import contextlib
import io
import os
import re
import sys
import tempfile
import unittest

EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples', 'crawlee',
)
if EXAMPLES not in sys.path:
    sys.path.insert(0, EXAMPLES)

try:
    import crawlee  # noqa: F401
    import crawler as dbc_crawler  # noqa: E402
    HAVE_CRAWLEE = True
except ImportError:
    HAVE_CRAWLEE = False

TOKEN_SHAPED = re.compile(r'[0-9A-Za-z_-]{60,}')


@unittest.skipUnless(HAVE_CRAWLEE, 'crawlee is not installed')
class TestCrawleeIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.username = os.getenv('DBC_TEST_USERNAME')
        cls.password = os.getenv('DBC_TEST_PASSWORD')
        if not (cls.username and cls.password):
            raise unittest.SkipTest(
                'Skipping Crawlee integration tests: missing '
                'DBC_TEST_USERNAME/DBC_TEST_PASSWORD'
            )

    def _skip_if_insufficient_funds(self, err):
        message = str(err).lower()
        if any(word in message for word in (
                'insufficient-funds', 'low balance',
                'check your credentials and/or balance')):
            self.skipTest(
                'Skipping Crawlee integration test: insufficient funds'
            )

    def test_the_crawler_solves_the_demo(self):
        workdir = tempfile.mkdtemp(prefix='crawlee-live-')
        keys = ('DBC_USERNAME', 'DBC_PASSWORD', 'CRAWLEE_STORAGE_DIR')
        backup = {key: os.environ.get(key) for key in keys}
        previous_cwd = os.getcwd()
        printed = io.StringIO()

        try:
            os.environ['DBC_USERNAME'] = self.username
            os.environ['DBC_PASSWORD'] = self.password
            # the crawler writes its storage under the working directory:
            # keep it out of the repository
            os.environ['CRAWLEE_STORAGE_DIR'] = os.path.join(
                workdir, 'storage')
            os.chdir(workdir)
            with contextlib.redirect_stdout(printed):
                items = asyncio.run(dbc_crawler.main())
        except Exception as err:
            self._skip_if_insufficient_funds(err)
            raise
        finally:
            os.chdir(previous_cwd)
            for key, value in backup.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

        self.assertTrue(items, 'the crawler pushed no result')
        self.assertTrue(items[0].get('verified'),
                        'the crawler did not verify the page: %r' % items[0])

        output = printed.getvalue()
        self.assertIn('CRAWL_OK', output)

        # The token is a value the crawler never prints: the solver does
        # not log it, the hooks do not log it and only the outcome is
        # written, so nothing that looks like one may appear here.
        # Separators of dashes are ignored: a token has letters and
        # digits, a rule does not.
        suspicious = [
            word for word in TOKEN_SHAPED.findall(output)
            if re.search(r'[0-9]', word) and re.search(r'[A-Za-z]', word)
        ]
        self.assertEqual(
            suspicious, [],
            'the Crawlee output leaked a token: %r' % suspicious[:1])


if __name__ == '__main__':
    unittest.main()
