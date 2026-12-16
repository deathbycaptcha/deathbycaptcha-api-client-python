"""Unit tests for the Browser-Use solvers.

No network and no browser: the client is replaced by a mock and the page
by a stand-in with the two methods the solvers use. These tests check
the arguments that reach the service, the script that writes the token
and the value the action hands back. The live path is
test_browser_use_integration.py.
"""

import importlib.util
import io
import json
import os
import unittest
from contextlib import redirect_stdout
from unittest import mock

EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples', 'browser_use',
)


def _load_solver():
    # Loaded under its own name: other examples ship a module called
    # ``solver``, and the tests of both share one process.
    spec = importlib.util.spec_from_file_location(
        'browser_use_example_solver', os.path.join(EXAMPLES, 'solver.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


solver = _load_solver()


CLEAN_ENV = {}


class FakePage(object):
    """The two calls the solvers make on a page, and nothing else."""

    def __init__(self, sitekeys=(), evaluate_result=True, body=''):
        self.sitekeys = list(sitekeys)
        self.evaluate_result = evaluate_result
        self.body = body
        self.evaluated = []
        self.clicked = []

    def query_selector_all(self, selector):
        elements = []
        for key in self.sitekeys:
            element = mock.MagicMock()
            element.get_attribute.return_value = key
            elements.append(element)
        return elements

    def evaluate(self, script, arg=None):
        self.evaluated.append((script, arg))
        if script == solver.BODY_SCRIPT:
            return self.body
        return self.evaluate_result

    def click(self, selector):
        self.clicked.append(selector)


def solved(**env):
    client = mock.MagicMock()
    client.decode.return_value = {
        'captcha': 7, 'text': 'TOKEN', 'is_correct': True,
    }
    with mock.patch.dict(os.environ, dict(CLEAN_ENV, **env), clear=True):
        with mock.patch('deathbycaptcha.HttpClient', return_value=client):
            token = solver.solve_recaptcha_v2('6Le-site',
                                              'https://example.test/')
    return token, client


class TestSolveRecaptchaV2(unittest.TestCase):

    def test_asks_for_a_token_with_the_page_values(self):
        token, client = solved(DBC_USERNAME='user', DBC_PASSWORD='pass')

        self.assertEqual(token, 'TOKEN')
        kwargs = client.decode.call_args.kwargs
        self.assertEqual(kwargs['type'], 4)
        self.assertEqual(
            json.loads(kwargs['token_params']),
            {'googlekey': '6Le-site', 'pageurl': 'https://example.test/'},
        )
        self.assertEqual(kwargs['timeout'], 0)

    def test_passes_a_timeout_only_when_one_was_asked_for(self):
        client = mock.MagicMock()
        client.decode.return_value = {'captcha': 7, 'text': 'TOKEN'}
        with mock.patch.dict(os.environ, dict(CLEAN_ENV,
                                              DBC_USERNAME='u',
                                              DBC_PASSWORD='p'),
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                solver.solve_recaptcha_v2('k', 'https://x.test/', timeout=45)

        self.assertEqual(client.decode.call_args.kwargs['timeout'], 45)

    def test_the_client_never_goes_verbose(self):
        _, client = solved(DBC_USERNAME='user', DBC_PASSWORD='pass')

        self.assertFalse(client.is_verbose)

    def test_refuses_a_sitekey_without_a_page(self):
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
        client = mock.MagicMock()
        client.decode.return_value = {'captcha': 7, 'text': 'TOKEN'}
        with mock.patch.dict(os.environ, dict(CLEAN_ENV,
                                              DBC_AUTHTOKEN='the-token'),
                             clear=True):
            with mock.patch('deathbycaptcha.HttpClient',
                            return_value=client) as cls:
                solver.solve_recaptcha_v2('k', 'https://x.test/')

        cls.assert_called_once_with(None, None, 'the-token')

    def test_fails_when_there_are_no_credentials(self):
        with mock.patch.dict(os.environ, CLEAN_ENV, clear=True):
            with self.assertRaisesRegex(RuntimeError, 'DBC_AUTHTOKEN'):
                solver.solve_recaptcha_v2('k', 'https://x.test/')

    def test_never_prints_the_token(self):
        with redirect_stdout(io.StringIO()) as out:
            solved(DBC_USERNAME='user', DBC_PASSWORD='pass')

        self.assertNotIn('TOKEN', out.getvalue())


class TestReadSitekey(unittest.TestCase):

    def test_reads_the_first_widget_that_has_one(self):
        page = FakePage(sitekeys=['', '6Le-first', '6Le-second'])

        self.assertEqual(solver.read_sitekey(page), '6Le-first')

    def test_returns_none_without_a_widget(self):
        self.assertIsNone(solver.read_sitekey(FakePage()))


class TestInjection(unittest.TestCase):

    def test_passes_the_token_as_an_argument_never_as_source(self):
        page = FakePage()

        self.assertTrue(solver.inject_token(page, 'TOKEN'))

        script, arg = page.evaluated[-1]
        self.assertIs(script, solver.INJECT_SCRIPT)
        self.assertEqual(arg, 'TOKEN')
        self.assertNotIn('TOKEN', script)

    def test_reports_a_page_without_the_response_field(self):
        page = FakePage(evaluate_result=False)

        self.assertFalse(solver.inject_token(page, 'TOKEN'))

    def test_submits_the_form_through_request_submit(self):
        page = FakePage()

        self.assertTrue(solver.submit(page))

        self.assertEqual(page.evaluated[-1][0], solver.SUBMIT_SCRIPT)

    def test_clicks_the_button_when_one_is_given(self):
        page = FakePage()

        solver.submit(page, '#recaptcha-demo-submit')

        self.assertEqual(page.clicked, ['#recaptcha-demo-submit'])


class TestPageRefused(unittest.TestCase):

    def test_detects_the_demo_wording(self):
        page = FakePage(body='Verification failed. Try again.')

        self.assertTrue(solver.page_refused(page))

    def test_detects_the_widget_error(self):
        page = FakePage(body='error-codes: invalid-input-response')

        self.assertTrue(solver.page_refused(page))

    def test_accepts_a_clean_page(self):
        page = FakePage(body='Verification Success... Hooray!')

        self.assertFalse(solver.page_refused(page))


if __name__ == '__main__':
    unittest.main()
