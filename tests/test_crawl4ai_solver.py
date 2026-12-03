"""Unit tests for the Crawl4AI solvers.

No network and no browser: the client is replaced by a mock, so these
tests check the arguments that reach it and the value the hook would
hand back to the page. The live path is test_crawl4ai_integration.py.
"""

import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples', 'crawl4ai',
)
if EXAMPLES not in sys.path:
    sys.path.insert(0, EXAMPLES)

import solver  # noqa: E402


# clear=True drops every variable of the environment; CLEAN_ENV adds
# none back, so the client finds no credentials unless the test passes
# its own
CLEAN_ENV = {}


class TestSolveRecaptchaV2(unittest.TestCase):

    def _decode(self, result=None, **env):
        client = mock.MagicMock()
        client.decode.return_value = result or {
            'captcha': 7, 'text': 'TOKEN', 'is_correct': True,
        }
        with mock.patch.dict(os.environ, dict(CLEAN_ENV, **env), clear=True):
            with mock.patch('deathbycaptcha.HttpClient',
                            return_value=client) as cls:
                token = solver.solve_recaptcha_v2(
                    '6Le-site', 'https://example.test/')
        return token, client, cls

    def test_asks_for_a_token_with_the_page_values(self):
        token, client, _ = self._decode(
            DBC_USERNAME='user', DBC_PASSWORD='pass')

        self.assertEqual(token, 'TOKEN')
        client.decode.assert_called_once()
        kwargs = client.decode.call_args.kwargs
        self.assertEqual(kwargs['type'], 4)
        self.assertEqual(
            json.loads(kwargs['token_params']),
            {'googlekey': '6Le-site', 'pageurl': 'https://example.test/'},
        )
        # an empty timeout keeps the client's own default
        self.assertEqual(kwargs['timeout'], 0)

    def test_passes_a_timeout_only_when_one_was_asked_for(self):
        client = mock.MagicMock()
        client.decode.return_value = {
            'captcha': 7, 'text': 'TOKEN', 'is_correct': True,
        }
        with mock.patch.dict(os.environ, dict(CLEAN_ENV,
                                              DBC_USERNAME='u',
                                              DBC_PASSWORD='p'),
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                solver.solve_recaptcha_v2('k', 'https://x.test/', timeout=45)

        self.assertEqual(client.decode.call_args.kwargs['timeout'], 45)

    def test_the_client_never_goes_verbose(self):
        _, client, _ = self._decode(
            DBC_USERNAME='user', DBC_PASSWORD='pass')

        self.assertFalse(client.is_verbose)

    def test_refuses_a_pagekey_without_a_page(self):
        with mock.patch.dict(os.environ, dict(CLEAN_ENV,
                                              DBC_USERNAME='u',
                                              DBC_PASSWORD='p'),
                             clear=True):
            with self.assertRaisesRegex(RuntimeError, 'sitekey'):
                solver.solve_recaptcha_v2('', 'https://x.test/')
            with self.assertRaisesRegex(RuntimeError, 'pageurl'):
                solver.solve_recaptcha_v2('k', '  ')

    def test_fails_with_a_message_when_the_service_returns_no_solution(self):
        client = mock.MagicMock()
        client.decode.return_value = {'captcha': 7, 'text': ''}
        with mock.patch.dict(os.environ, dict(CLEAN_ENV,
                                              DBC_USERNAME='u',
                                              DBC_PASSWORD='p'),
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                with self.assertRaisesRegex(RuntimeError, 'no solution'):
                    solver.solve_recaptcha_v2('k', 'https://x.test/')

    def test_uses_the_authtoken_when_there_is_one(self):
        _, _, cls = self._decode(DBC_AUTHTOKEN='the-token')

        cls.assert_called_once_with(None, None, 'the-token')

    def test_fails_when_there_are_no_credentials(self):
        with mock.patch.dict(os.environ, CLEAN_ENV, clear=True):
            with self.assertRaisesRegex(RuntimeError, 'DBC_AUTHTOKEN'):
                solver.solve_recaptcha_v2('k', 'https://x.test/')

    def test_never_prints_the_token(self):
        with redirect_stdout(io.StringIO()) as out:
            self._decode(DBC_USERNAME='user', DBC_PASSWORD='pass')

        self.assertNotIn('TOKEN', out.getvalue())


class TestBalance(unittest.TestCase):

    def test_returns_the_balance_as_a_number(self):
        client = mock.MagicMock()
        client.get_balance.return_value = 5678
        with mock.patch.dict(os.environ, dict(CLEAN_ENV,
                                              DBC_USERNAME='u',
                                              DBC_PASSWORD='p'),
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                self.assertEqual(solver.balance(), 5678)

    def test_fails_when_the_service_answers_nothing(self):
        client = mock.MagicMock()
        client.get_balance.return_value = None
        with mock.patch.dict(os.environ, dict(CLEAN_ENV,
                                              DBC_USERNAME='u',
                                              DBC_PASSWORD='p'),
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                with self.assertRaisesRegex(RuntimeError, 'balance'):
                    solver.balance()


if __name__ == '__main__':
    unittest.main()
