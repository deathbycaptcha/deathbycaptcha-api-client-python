"""Live test for the Browser-Use example.

Browser-Use drives its loop with a model, so the agent half needs a key
this test does not use. The half that decides the outcome — read the
sitekey, solve type 4, write the token and submit — runs here with
Playwright against the live API and reCAPTCHA's own demo page, through
the same solver the registered action calls. It skips itself when
Playwright or the credentials are missing, and never prints the token.
"""

import contextlib
import importlib.util
import io
import os
import re
import sys
import unittest

try:
    from playwright.sync_api import sync_playwright  # noqa: F401
    HAVE_PLAYWRIGHT = True
except ImportError:
    HAVE_PLAYWRIGHT = False

EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples', 'browser_use',
)


def _load_runner():
    # Loaded under its own names with the global ``solver`` restored:
    # other examples ship a module with that name in the same process.
    saved = sys.modules.get('solver')
    spec = importlib.util.spec_from_file_location(
        'browser_use_example_solver', os.path.join(EXAMPLES, 'solver.py'))
    solver_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(solver_module)
    sys.modules['solver'] = solver_module
    try:
        spec = importlib.util.spec_from_file_location(
            'browser_use_example_run', os.path.join(EXAMPLES, 'run.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        if saved is None:
            sys.modules.pop('solver', None)
        else:
            sys.modules['solver'] = saved
    return module


if HAVE_PLAYWRIGHT:
    dbc_run = _load_runner()

TOKEN_SHAPED = re.compile(r'[0-9A-Za-z_-]{60,}')


@unittest.skipUnless(HAVE_PLAYWRIGHT, 'playwright is not installed')
class TestBrowserUseIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.username = os.getenv('DBC_TEST_USERNAME')
        cls.password = os.getenv('DBC_TEST_PASSWORD')
        if not (cls.username and cls.password):
            raise unittest.SkipTest(
                'Skipping Browser-Use integration tests: missing '
                'DBC_TEST_USERNAME/DBC_TEST_PASSWORD'
            )

    def _skip_if_insufficient_funds(self, err):
        message = str(err).lower()
        if any(word in message for word in (
                'insufficient-funds', 'low balance',
                'check your credentials and/or balance')):
            self.skipTest(
                'Skipping Browser-Use integration test: insufficient funds'
            )

    def test_the_solver_and_the_injection_pass_the_demo(self):
        url = os.getenv('DBC_RECAPTCHA_DEMO_URL',
                        'https://www.google.com/recaptcha/api2/demo')
        keys = ('DBC_USERNAME', 'DBC_PASSWORD')
        backup = {key: os.environ.get(key) for key in keys}
        printed = io.StringIO()

        os.environ['DBC_USERNAME'] = self.username
        os.environ['DBC_PASSWORD'] = self.password
        os.environ.pop('DBC_AUTHTOKEN', None)
        try:
            with contextlib.redirect_stdout(printed):
                accepted = dbc_run.run(url, timeout=0, headless=True)
        except Exception as err:
            self._skip_if_insufficient_funds(err)
            raise
        finally:
            for key, value in backup.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

        self.assertTrue(accepted, 'the demo did not confirm the submission')

        output = printed.getvalue()
        self.assertIn('Token received', output)
        suspicious = [
            word for word in TOKEN_SHAPED.findall(output)
            if re.search(r'[0-9]', word) and re.search(r'[A-Za-z]', word)
        ]
        self.assertEqual(
            suspicious, [],
            'the Browser-Use output leaked a token: %r' % suspicious[:1])


if __name__ == '__main__':
    unittest.main()
