"""The Browser-Use controller action for the example.

Registers one action, ``solve_recaptcha_v2``, so the agent resolves the
challenge and goes on with its task instead of retrying the same click.
The action receives the browser session Browser-Use injects, reads the
sitekey and the page URL off the current page, solves type 4, writes
the token and submits the form in the same call. It answers with a
sentence, never the token: every action result stays in the model's
conversation.

Targets browser-use 0.13.x, which injects ``browser_session`` into an
action. Version 1.0 removed that injection — its tools receive only the
arguments the model passes, so the model would have to carry the token
in its own context; the README says so and shows what to change.

``browser_use`` is imported inside ``build_controller`` so the solver
and the Playwright runner work without the agent package installed.
"""

import asyncio

from solver import (
    BODY_SCRIPT,
    FAILURE_MARKERS,
    INJECT_SCRIPT,
    SITEKEY_SCRIPT,
    SUBMIT_SCRIPT,
    solve_recaptcha_v2,
)


def _refused(body):
    body = (body or '').lower()
    return any(marker in body for marker in FAILURE_MARKERS)


async def solve_on_page(browser_session, submit_selector=None, timeout=0,
                        settle_seconds=2.0):
    """Run the whole action over a Browser-Use browser session.

    Returns ``{'success': bool, 'message': str}``. The message never
    contains the token.
    """
    page = await browser_session.get_current_page()
    if page is None:
        return {'success': False, 'message': 'There is no page open.'}

    sitekey = (await page.evaluate(SITEKEY_SCRIPT) or '').strip()
    if not sitekey:
        return {'success': False,
                'message': 'This page carries no reCAPTCHA v2 widget.'}

    pageurl = await page.get_url()
    loop = asyncio.get_running_loop()
    try:
        token = await loop.run_in_executor(
            None, solve_recaptcha_v2, sitekey, pageurl, timeout)
    except RuntimeError as error:
        return {'success': False, 'message': str(error)}
    except Exception:  # noqa: BLE001 - the action reports, never crashes the run
        return {'success': False,
                'message': 'The DeathByCaptcha request failed: check the '
                           'credentials, the balance and the network.'}

    if not token:
        return {'success': False, 'message': 'No token was received.'}

    if not await page.evaluate(INJECT_SCRIPT, token):
        return {'success': False,
                'message': 'The page has no g-recaptcha-response field.'}

    submitted = False
    if submit_selector:
        buttons = await page.get_elements_by_css_selector(submit_selector)
        if buttons:
            await buttons[0].click()
            submitted = True
    if not submitted:
        await page.evaluate(SUBMIT_SCRIPT)

    if settle_seconds:
        await asyncio.sleep(settle_seconds)

    body = await page.evaluate(BODY_SCRIPT)
    if _refused(body):
        return {'success': False,
                'message': 'The page refused the token: check that the '
                           'sitekey and the page URL match this page and '
                           'that the browser uses the same proxy as the '
                           'service.'}
    return {'success': True,
            'message': 'The reCAPTCHA v2 token was written into the form '
                       'and submitted. Check the page for the result and '
                       'continue the task.'}


def build_controller():
    """Return a browser-use Controller with the solve action registered."""
    from browser_use import ActionResult, Controller
    from browser_use.browser.session import BrowserSession

    controller = Controller()

    @controller.action(
        'Solve the reCAPTCHA v2 widget on the current page with '
        'DeathByCaptcha and submit the form'
    )
    async def solve_recaptcha_v2(browser_session: BrowserSession):
        result = await solve_on_page(browser_session)
        if not result['success']:
            return ActionResult(extracted_content=None,
                                error=result['message'])
        return ActionResult(extracted_content=result['message'])

    return controller
