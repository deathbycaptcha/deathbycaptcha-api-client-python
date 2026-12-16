"""Unit tests for the Browser-Use controller action.

No network, no browser and no agent package: the browser session is a
stand-in with the methods the action calls, and the DeathByCaptcha
client is a mock. They check what the action does with the page, what
it hands back to the agent and that the token never appears in the
message. The live path is test_browser_use_integration.py; the
registration against the real package is checked by installing
browser-use 0.13 and calling build_controller (see the README).
"""

import asyncio
import importlib.util
import json
import os
import sys
import unittest
from unittest import mock

EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples', 'browser_use',
)


def _load_example():
    # Both modules load under their own names and the global ``solver``
    # is restored: other examples ship a module with that name, and the
    # tests share one process.
    saved = sys.modules.get('solver')
    spec = importlib.util.spec_from_file_location(
        'browser_use_example_solver', os.path.join(EXAMPLES, 'solver.py'))
    solver_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(solver_module)
    sys.modules['solver'] = solver_module
    try:
        spec = importlib.util.spec_from_file_location(
            'browser_use_example_action', os.path.join(EXAMPLES, 'action.py'))
        action_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(action_module)
    finally:
        if saved is None:
            sys.modules.pop('solver', None)
        else:
            sys.modules['solver'] = saved
    return solver_module, action_module


solver, action = _load_example()


class FakeElement(object):

    def __init__(self, page):
        self.page = page

    async def click(self):
        self.page.clicked += 1


class FakePage(object):

    def __init__(self, sitekey='6Le-site', url='https://example.test/',
                 body='', has_field=True, buttons=1):
        self.sitekey = sitekey
        self.url = url
        self.body = body
        self.has_field = has_field
        self.buttons = buttons
        self.clicked = 0
        self.calls = []

    async def evaluate(self, script, arg=None):
        self.calls.append((script, arg))
        if script == solver.SITEKEY_SCRIPT:
            return self.sitekey
        if script == solver.INJECT_SCRIPT:
            return self.has_field
        if script == solver.SUBMIT_SCRIPT:
            return True
        if script == solver.BODY_SCRIPT:
            return self.body
        return ''

    async def get_url(self):
        return self.url

    async def get_elements_by_css_selector(self, selector):
        return [FakeElement(self) for _ in range(self.buttons)]


class FakeSession(object):

    def __init__(self, page):
        self.page = page

    async def get_current_page(self):
        return self.page


def run_action(session, **kwargs):
    client = mock.MagicMock()
    client.decode.return_value = {
        'captcha': 7, 'text': 'TOKEN', 'is_correct': True,
    }
    env = dict(os.environ, DBC_USERNAME='user', DBC_PASSWORD='pass')
    env.pop('DBC_AUTHTOKEN', None)
    with mock.patch.dict(os.environ, env, clear=True):
        with mock.patch('deathbycaptcha.HttpClient', return_value=client):
            result = asyncio.run(action.solve_on_page(session, **kwargs))
    return result, client


class TestSolveOnPage(unittest.TestCase):

    def test_solves_injects_and_clicks_the_button(self):
        page = FakePage()
        result, client = run_action(FakeSession(page),
                                    submit_selector='#submit',
                                    settle_seconds=0)

        self.assertTrue(result['success'])
        self.assertEqual(page.clicked, 1)
        kwargs = client.decode.call_args.kwargs
        self.assertEqual(kwargs['type'], 4)
        self.assertEqual(
            json.loads(kwargs['token_params']),
            {'googlekey': '6Le-site', 'pageurl': 'https://example.test/'},
        )
        injected = [arg for script, arg in page.calls
                    if script == solver.INJECT_SCRIPT]
        self.assertEqual(injected, ['TOKEN'])

    def test_falls_back_to_submitting_the_form(self):
        page = FakePage()
        result, _ = run_action(FakeSession(page), settle_seconds=0)

        self.assertTrue(result['success'])
        scripts = [script for script, _ in page.calls]
        self.assertIn(solver.SUBMIT_SCRIPT, scripts)
        self.assertEqual(page.clicked, 0)

    def test_never_puts_the_token_in_the_message(self):
        page = FakePage()
        result, _ = run_action(FakeSession(page), settle_seconds=0)

        self.assertNotIn('TOKEN', result['message'])

    def test_reports_a_refused_token_as_a_failure(self):
        page = FakePage(body='Verification failed. Try again.')
        result, _ = run_action(FakeSession(page), settle_seconds=0)

        self.assertFalse(result['success'])
        self.assertIn('refused', result['message'])

    def test_reports_a_page_without_a_page(self):
        result, _ = run_action(FakeSession(None), settle_seconds=0)

        self.assertFalse(result['success'])
        self.assertIn('no page', result['message'].lower())

    def test_reports_a_page_without_a_widget(self):
        page = FakePage(sitekey='')
        result, client = run_action(FakeSession(page), settle_seconds=0)

        self.assertFalse(result['success'])
        self.assertIn('no reCAPTCHA', result['message'])
        client.decode.assert_not_called()

    def test_reports_a_page_without_the_response_field(self):
        page = FakePage(has_field=False)
        result, _ = run_action(FakeSession(page), settle_seconds=0)

        self.assertFalse(result['success'])
        self.assertIn('g-recaptcha-response', result['message'])

    def test_reports_a_solve_error_without_logging_or_crashing(self):
        page = FakePage()
        client = mock.MagicMock()
        client.decode.side_effect = RuntimeError('DeathByCaptcha returned no solution.')
        env = dict(os.environ, DBC_USERNAME='user', DBC_PASSWORD='pass')
        env.pop('DBC_AUTHTOKEN', None)
        with mock.patch.dict(os.environ, env, clear=True):
            with mock.patch('deathbycaptcha.HttpClient', return_value=client):
                result = asyncio.run(
                    action.solve_on_page(FakeSession(page), settle_seconds=0))

        self.assertFalse(result['success'])
        self.assertIn('no solution', result['message'])


if __name__ == '__main__':
    unittest.main()
