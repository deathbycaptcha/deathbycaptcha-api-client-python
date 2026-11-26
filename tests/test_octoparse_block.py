"""Unit tests for the Octoparse AI block functions.

No network: the client is replaced by a fake, so these tests check the
arguments that reach it and the answers the block would hand back to the
flow. The live path lives in test_octoparse_integration.py.
"""

import json
import os
import sys
import unittest
from unittest import mock

EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples', 'octoparse',
)
if EXAMPLES not in sys.path:
    sys.path.insert(0, EXAMPLES)

import octoparse_block  # noqa: E402


class FakeClient(object):
    """Stands in for HttpClient and records what the block asked for."""

    def __init__(self, result=None, balance=1234, report_ok=True):
        self.result = result
        self.balance = balance
        self.report_ok = report_ok
        self.decode_calls = []
        self.reported = None
        self.is_verbose = True  # the block has to turn this off

    def decode(self, *args, **kwargs):
        self.decode_calls.append((args, kwargs))
        return self.result

    def get_balance(self):
        return self.balance

    def report(self, cid):
        self.reported = cid
        return self.report_ok


class EnvironmentTests(unittest.TestCase):

    def tearDown(self):
        for key in ('DBC_AUTHTOKEN', 'DBC_USERNAME', 'DBC_PASSWORD'):
            os.environ.pop(key, None)

    def test_no_credentials_is_a_clear_error(self):
        with self.assertRaises(RuntimeError) as ctx:
            octoparse_block._client()
        self.assertIn('DBC_AUTHTOKEN', str(ctx.exception))
        self.assertIn('DBC_USERNAME', str(ctx.exception))

    def test_authtoken_wins_over_username(self):
        os.environ['DBC_AUTHTOKEN'] = 'the-token'
        os.environ['DBC_USERNAME'] = 'someone'
        os.environ['DBC_PASSWORD'] = 'secret'
        client = octoparse_block._client()
        self.assertEqual(client.get_auth(), {'authtoken': 'the-token'})

    def test_username_and_password(self):
        os.environ['DBC_USERNAME'] = 'someone'
        os.environ['DBC_PASSWORD'] = 'secret'
        client = octoparse_block._client()
        self.assertEqual(client.get_auth(),
                         {'username': 'someone', 'password': 'secret'})

    def test_verbose_stays_off(self):
        os.environ['DBC_AUTHTOKEN'] = 'the-token'
        self.assertFalse(octoparse_block._client().is_verbose)


class ArgumentTests(unittest.TestCase):

    def setUp(self):
        self.client = FakeClient(result={'captcha': 7, 'text': 'answer',
                                         'is_correct': True})
        patcher = mock.patch.object(octoparse_block, '_client',
                                    return_value=self.client)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_seconds_keeps_the_client_default(self):
        # An empty value must not shorten the default timeout.
        self.assertEqual(octoparse_block._seconds(''), 0)
        self.assertEqual(octoparse_block._seconds(None), 0)
        self.assertEqual(octoparse_block._seconds('45'), 45)
        self.assertEqual(octoparse_block._seconds(' 30 '), 30)
        self.assertEqual(octoparse_block._seconds('soon'), 0)

    def test_solve_image_passes_the_path(self):
        text = octoparse_block.solve_image('/tmp/shot.png', '45')
        self.assertEqual(text, 'answer')
        args, kwargs = self.client.decode_calls[0]
        self.assertEqual(args, ('/tmp/shot.png', 45))
        self.assertEqual(kwargs, {})

    def test_solve_image_without_a_path(self):
        with self.assertRaises(RuntimeError):
            octoparse_block.solve_image('')

    def test_solve_recaptcha_v2(self):
        text = octoparse_block.solve_recaptcha_v2(
            '6Le-site', 'https://example.test/')
        self.assertEqual(text, 'answer')
        _, kwargs = self.client.decode_calls[0]
        self.assertEqual(kwargs['type'], 4)
        self.assertEqual(kwargs['timeout'], 0)
        self.assertEqual(
            json.loads(kwargs['token_params']),
            {'googlekey': '6Le-site', 'pageurl': 'https://example.test/'})

    def test_recaptcha_needs_both_arguments(self):
        with self.assertRaises(RuntimeError):
            octoparse_block.solve_recaptcha_v2('', 'https://example.test/')
        with self.assertRaises(RuntimeError):
            octoparse_block.solve_recaptcha_v2('6Le-site', '  ')

    def test_solve_recaptcha_v3_omits_empty_extras(self):
        octoparse_block.solve_recaptcha_v3('6Le-site',
                                           'https://example.test/')
        _, kwargs = self.client.decode_calls[0]
        self.assertEqual(kwargs['type'], 5)
        self.assertEqual(
            json.loads(kwargs['token_params']),
            {'googlekey': '6Le-site', 'pageurl': 'https://example.test/'})

    def test_solve_recaptcha_v3_with_extras(self):
        octoparse_block.solve_recaptcha_v3(
            '6Le-site', 'https://example.test/', 'submit_form', '0.6')
        _, kwargs = self.client.decode_calls[0]
        payload = json.loads(kwargs['token_params'])
        self.assertEqual(payload['action'], 'submit_form')
        self.assertEqual(payload['min_score'], '0.6')

    def test_solve_turnstile_uses_its_own_key(self):
        octoparse_block.solve_turnstile('0x4A-site',
                                        'https://example.test/')
        _, kwargs = self.client.decode_calls[0]
        self.assertEqual(kwargs['type'], 12)
        self.assertNotIn('token_params', kwargs)
        self.assertEqual(
            json.loads(kwargs['turnstile_params']),
            {'sitekey': '0x4A-site', 'pageurl': 'https://example.test/'})

    def test_no_solution_is_an_error_the_flow_can_show(self):
        self.client.result = {'captcha': 7, 'text': '', 'is_correct': False}
        with self.assertRaises(RuntimeError) as ctx:
            octoparse_block.solve_image('/tmp/shot.png')
        self.assertIn('no solution', str(ctx.exception))

    def test_balance_is_a_float(self):
        self.assertIsInstance(octoparse_block.get_balance(), float)
        self.assertEqual(octoparse_block.get_balance(), 1234.0)

    def test_report_accepts_a_text_id(self):
        self.assertEqual(octoparse_block.report('7'), 'reported')
        self.assertEqual(self.client.reported, 7)

    def test_report_rejects_a_text_id(self):
        self.client.report_ok = False
        self.assertEqual(octoparse_block.report('7'), 'not eligible')

    def test_report_refuses_a_non_numeric_id(self):
        with self.assertRaises(RuntimeError):
            octoparse_block.report('not-an-id')
        self.assertIsNone(self.client.reported)


if __name__ == '__main__':
    unittest.main()
