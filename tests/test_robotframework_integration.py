"""Live test for the Robot Framework example.

Runs the real demo suite with the real Robot runner against the live
API and checks three things: both cases passed, nothing that looks
like a token reached the console or the machine readable output, and
the SeleniumLibrary JavaScript log stayed at WARN. The unit tests in
test_robotframework_library.py need no network; this one skips itself
when Robot Framework or the credentials are missing.
"""

import os
import re
import subprocess
import sys
import tempfile
import unittest

EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples', 'robotframework',
)

try:
    import robot  # noqa: F401
    import SeleniumLibrary  # noqa: F401
    HAVE_ROBOT = True
except ImportError:
    HAVE_ROBOT = False

TOKEN_SHAPED = re.compile(r'[0-9A-Za-z_-]{60,}')


def _suspicious(text):
    """Long runs of letters and digits: a token has both, a rule of
    dashes and base64 assets of the log page are not mixed."""
    return [
        word for word in TOKEN_SHAPED.findall(text)
        if re.search(r'[0-9]', word) and re.search(r'[A-Za-z]', word)
    ]


@unittest.skipUnless(HAVE_ROBOT, 'robotframework is not installed')
class TestRobotFrameworkIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.username = os.getenv('DBC_TEST_USERNAME')
        cls.password = os.getenv('DBC_TEST_PASSWORD')
        if not (cls.username and cls.password):
            raise unittest.SkipTest(
                'Skipping Robot Framework integration tests: missing '
                'DBC_TEST_USERNAME/DBC_TEST_PASSWORD'
            )

    def test_the_demo_suite_solves_both_challenges(self):
        workdir = tempfile.mkdtemp(prefix='robot-live-')
        env = dict(os.environ)
        env['DBC_USERNAME'] = self.username
        env['DBC_PASSWORD'] = self.password

        result = subprocess.run(
            [sys.executable, '-m', 'robot', '--outputdir', workdir,
             'demo.robot'],
            cwd=EXAMPLES,
            env=env,
            capture_output=True,
            text=True,
            timeout=600,
        )
        output = f'{result.stdout}{result.stderr}'

        if result.returncode != 0:
            self.fail(f'the demo suite failed:\n{output[-3000:]}')

        self.assertIn('2 passed', output,
                      f'the suite did not report two passes:\n{output}')

        # The console: nothing token shaped may appear.
        self.assertEqual(
            _suspicious(output), [],
            f'the console leaked a token: {_suspicious(output)[:1]}')

        # The machine readable output: the suite runs at WARN, so the
        # assignment messages with the token are not recorded.
        with open(os.path.join(workdir, 'output.xml'), encoding='utf-8') as fh:
            xml = fh.read()
        self.assertEqual(
            _suspicious(xml), [],
            f'output.xml leaked a token: {_suspicious(xml)[:1]}')

        # And the log must not carry SeleniumLibrary's JavaScript
        # message at all: that message contains the arguments, which
        # is the token.
        with open(os.path.join(workdir, 'log.html'), encoding='utf-8') as fh:
            log = fh.read()
        self.assertNotIn('Executing JavaScript', log,
                         'the JavaScript log level is not WARN: the '
                         'token would be in log.html')


if __name__ == '__main__':
    unittest.main()
