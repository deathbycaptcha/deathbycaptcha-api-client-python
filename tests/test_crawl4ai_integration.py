"""Live test for the Crawl4AI example.

Runs the real crawler against the live API and checks that it extracted
the verification without printing a token. The unit tests in
test_crawl4ai_solver.py need no network; this one skips itself when
Crawl4AI or the credentials are missing.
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
    'examples', 'crawl4ai',
)
if EXAMPLES not in sys.path:
    sys.path.insert(0, EXAMPLES)

try:
    import crawl4ai  # noqa: F401
    import crawler as dbc_crawler  # noqa: E402
    HAVE_CRAWL4AI = True
except ImportError:
    HAVE_CRAWL4AI = False

TOKEN_SHAPED = re.compile(r'[0-9A-Za-z_-]{60,}')


@unittest.skipUnless(HAVE_CRAWL4AI, 'crawl4ai is not installed')
class TestCrawl4AIIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.username = os.getenv('DBC_TEST_USERNAME')
        cls.password = os.getenv('DBC_TEST_PASSWORD')
        if not (cls.username and cls.password):
            raise unittest.SkipTest(
                'Skipping Crawl4AI integration tests: missing '
                'DBC_TEST_USERNAME/DBC_TEST_PASSWORD'
            )

    def _skip_if_insufficient_funds(self, err):
        message = str(err).lower()
        if any(word in message for word in (
                'insufficient-funds', 'low balance',
                'check your credentials and/or balance')):
            self.skipTest(
                'Skipping Crawl4AI integration test: insufficient funds'
            )

    def test_the_crawler_solves_and_extracts_the_demo(self):
        workdir = tempfile.mkdtemp(prefix='crawl4ai-live-')
        keys = ('DBC_USERNAME', 'DBC_PASSWORD')
        backup = {key: os.environ.get(key) for key in keys}
        previous_cwd = os.getcwd()
        printed = io.StringIO()

        try:
            os.environ['DBC_USERNAME'] = self.username
            os.environ['DBC_PASSWORD'] = self.password
            # keep anything the crawler writes out of the repository
            os.chdir(workdir)
            with contextlib.redirect_stdout(printed):
                entries = asyncio.run(dbc_crawler.main())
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

        self.assertTrue(entries, 'the crawler returned no result')
        extracted = entries[0]['extracted']
        self.assertTrue(
            any(item.get('success') for item in extracted),
            'the extraction did not find the verification: %r' % extracted,
        )

        output = printed.getvalue()
        self.assertIn('CRAWL_OK', output)

        # The token is a value the crawler never prints: the solver does
        # not log it, the hook does not log it and only the outcome is
        # written, so nothing that looks like one may appear here.
        # Separators of dashes are ignored: a token has letters and
        # digits, a rule does not.
        suspicious = [
            word for word in TOKEN_SHAPED.findall(output)
            if re.search(r'[0-9]', word) and re.search(r'[A-Za-z]', word)
        ]
        self.assertEqual(
            suspicious, [],
            'the Crawl4AI output leaked a token: %r' % suspicious[:1])


if __name__ == '__main__':
    unittest.main()
