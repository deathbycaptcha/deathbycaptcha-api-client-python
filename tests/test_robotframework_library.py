"""Unit tests for the Robot Framework library.

No network and no browser: the client is replaced by a mock, so these
tests check the arguments that reach it and the value the keyword
hands back to the suite. The live path is test_robotframework_integration.py.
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
    'examples', 'robotframework',
)
if EXAMPLES not in sys.path:
    sys.path.insert(0, EXAMPLES)

import DeathByCaptcha as robot_library  # noqa: E402


def library(**kwargs):
    return robot_library.DeathByCaptcha(**kwargs)


class TestSolveRecaptchaV2(unittest.TestCase):

    def _decode(self, result=None, env=None, **lib_kwargs):
        client = mock.MagicMock()
        client.decode.return_value = result or {
            'captcha': 7, 'text': 'TOKEN', 'is_correct': True,
        }
        with mock.patch.dict(os.environ, env or {}, clear=True):
            with mock.patch('deathbycaptcha.HttpClient',
                            return_value=client) as cls:
                token = library(**lib_kwargs).solve_recaptcha_v2(
                    '6Le-site', 'https://example.test/')
        return token, client, cls

    def test_asks_for_a_token_with_the_page_values(self):
        token, client, _ = self._decode(env={'DBC_USERNAME': 'u',
                                             'DBC_PASSWORD': 'p'})

        self.assertEqual(token, 'TOKEN')
        client.decode.assert_called_once()
        kwargs = client.decode.call_args.kwargs
        self.assertEqual(kwargs['type'], 4)
        self.assertEqual(
            json.loads(kwargs['token_params']),
            {'googlekey': '6Le-site', 'pageurl': 'https://example.test/'},
        )
        # an empty value keeps the client's own default
        self.assertEqual(kwargs['timeout'], 0)

    def test_passes_a_timeout_only_when_one_was_asked_for(self):
        client = mock.MagicMock()
        client.decode.return_value = {'captcha': 7, 'text': 'TOKEN'}
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                # Robot hands arguments over as text, like '45'
                library().solve_recaptcha_v2(
                    'k', 'https://x.test/', timeout='45')

        self.assertEqual(client.decode.call_args.kwargs['timeout'], 45)

    def test_constructor_arguments_override_the_environment(self):
        _, _, cls = self._decode(env={'DBC_USERNAME': 'env-user',
                                      'DBC_PASSWORD': 'env-pass'},
                                 username='arg-user', password='arg-pass')

        cls.assert_called_once_with('arg-user', 'arg-pass')

    def test_uses_the_authtoken_when_there_is_one(self):
        _, _, cls = self._decode(env={'DBC_AUTHTOKEN': 'the-token'})

        cls.assert_called_once_with(None, None, 'the-token')

    def test_the_client_never_goes_verbose(self):
        _, client, _ = self._decode(env={'DBC_USERNAME': 'u',
                                         'DBC_PASSWORD': 'p'})

        self.assertFalse(client.is_verbose)

    def test_refuses_a_pagekey_without_a_page(self):
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient'):
                lib = library()
                with self.assertRaisesRegex(RuntimeError, 'sitekey'):
                    lib.solve_recaptcha_v2('', 'https://x.test/')
                with self.assertRaisesRegex(RuntimeError, 'pageurl'):
                    lib.solve_recaptcha_v2('k', '  ')

    def test_fails_with_a_message_when_the_service_returns_no_solution(self):
        client = mock.MagicMock()
        client.decode.return_value = {'captcha': 7, 'text': ''}
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                with self.assertRaisesRegex(RuntimeError, 'no solution'):
                    library().solve_recaptcha_v2('k', 'https://x.test/')

    def test_fails_when_there_are_no_credentials(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, 'DBC_AUTHTOKEN'):
                library().solve_recaptcha_v2('k', 'https://x.test/')

    def test_never_prints_the_token(self):
        with redirect_stdout(io.StringIO()) as out:
            self._decode(env={'DBC_USERNAME': 'u', 'DBC_PASSWORD': 'p'})

        self.assertNotIn('TOKEN', out.getvalue())


class TestOtherKeywords(unittest.TestCase):

    def _client(self, result=None, balance=1234):
        client = mock.MagicMock()
        client.decode.return_value = result or {
            'captcha': 7, 'text': 'TOKEN', 'is_correct': True,
        }
        client.get_balance.return_value = balance
        return client

    def test_solve_image_uploads_the_path(self):
        client = self._client()
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                text = library().solve_image('/tmp/shot.png')

        self.assertEqual(text, 'TOKEN')
        args = client.decode.call_args
        self.assertEqual(args.args[0], '/tmp/shot.png')
        self.assertEqual(args.args[1], 0)

    def test_solve_image_refuses_an_empty_path(self):
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient'):
                with self.assertRaisesRegex(RuntimeError, 'image_path'):
                    library().solve_image('  ')

    def test_turnstile_uses_its_own_parameter_key(self):
        client = self._client()
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                library().solve_turnstile('0x4A', 'https://x.test')

        kwargs = client.decode.call_args.kwargs
        self.assertEqual(kwargs['type'], 12)
        self.assertNotIn('token_params', kwargs)
        self.assertEqual(
            json.loads(kwargs['turnstile_params']),
            {'sitekey': '0x4A', 'pageurl': 'https://x.test'},
        )

    def test_recaptcha_v3_sends_action_and_score_as_text(self):
        client = self._client()
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                library().solve_recaptcha_v3(
                    'k', 'https://x.test', action='login',
                    min_score='0.6')

        kwargs = client.decode.call_args.kwargs
        self.assertEqual(kwargs['type'], 5)
        self.assertEqual(
            json.loads(kwargs['token_params']),
            {'googlekey': 'k', 'pageurl': 'https://x.test',
             'action': 'login', 'min_score': 0.6},
        )

    def test_get_balance_returns_an_int(self):
        client = self._client(balance=5678)
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                self.assertEqual(library().get_balance(), 5678)

    def test_get_balance_fails_when_the_service_answers_nothing(self):
        client = self._client(balance=None)
        with mock.patch.dict(os.environ, {'DBC_USERNAME': 'u',
                                          'DBC_PASSWORD': 'p'},
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                with self.assertRaisesRegex(RuntimeError, 'balance'):
                    library().get_balance()


if __name__ == '__main__':
    unittest.main()
