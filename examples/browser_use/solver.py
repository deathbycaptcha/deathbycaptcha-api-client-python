"""DeathByCaptcha solvers for the Browser-Use example.

The functions here are the half that does not need a model: read the
reCAPTCHA v2 sitekey off the page, ask DeathByCaptcha for a token, write
it where the page reads it and say whether the page accepted it.
Browser-Use hands the page object to the registered action in
``action.py``, so the same functions serve the agent loop and the plain
Playwright runner in ``run.py``.

Credentials come from the environment of the machine that runs the
agent (``DBC_AUTHTOKEN`` or ``DBC_USERNAME``/``DBC_PASSWORD``), never
from the code. The token is never logged: it is returned as a value and
nothing here prints it.
"""

import json
import os

import deathbycaptcha

# The wording a page uses when it refuses a token. The demo page of
# reCAPTCHA v2 answers "Verification failed", the widget's own error is
# one of the two input markers, and a form built on the demo usually
# repeats "check the captcha".
FAILURE_MARKERS = (
    'verification failed',
    'check failed',
    'invalid-input-response',
    'missing-input-response',
    'please check the captcha',
)

# Writes the token into the response field, fires the events the widget
# listens to and walks the widget configuration for its callback. One
# call, so nothing can overwrite the value between the write and the
# submit. The token travels as an argument, never as source code.
INJECT_SCRIPT = """(token) => {
    const field = document.getElementById('g-recaptcha-response')
        || document.querySelector('textarea[name="g-recaptcha-response"]');
    if (!field) {
        return false;
    }

    field.style.display = 'block';
    field.value = token;
    field.innerHTML = token;
    field.dispatchEvent(new Event('input', { bubbles: true }));
    field.dispatchEvent(new Event('change', { bubbles: true }));

    const clients = window.___grecaptcha_cfg && window.___grecaptcha_cfg.clients;
    if (!clients) {
        return true;
    }
    for (const key of Object.keys(clients)) {
        const client = clients[key];
        for (const inner of Object.keys(client)) {
            const item = client[inner];
            if (item && typeof item.callback === 'function') {
                item.callback(token);
                return true;
            }
            if (item && item.W && typeof item.W.callback === 'function') {
                item.W.callback(token);
                return true;
            }
        }
    }
    return true;
}"""

SUBMIT_SCRIPT = """() => {
    const form = document.querySelector('form');
    if (!form) {
        return false;
    }
    if (typeof form.requestSubmit === 'function') {
        form.requestSubmit();
    } else {
        form.submit();
    }
    return true;
}"""

BODY_SCRIPT = "() => document.body ? document.body.innerText || '' : ''"

SITEKEY_SCRIPT = """() => {
    const element = document.querySelector('[data-sitekey]');
    return element ? (element.getAttribute('data-sitekey') || '') : '';
}"""


def build_client():
    """Build a client from the environment. Verbose stays off."""
    authtoken = os.getenv('DBC_AUTHTOKEN') or None
    username = os.getenv('DBC_USERNAME') or None
    password = os.getenv('DBC_PASSWORD') or None

    if authtoken:
        client = deathbycaptcha.HttpClient(None, None, authtoken)
    elif username and password:
        client = deathbycaptcha.HttpClient(username, password)
    else:
        raise RuntimeError(
            'DeathByCaptcha: set DBC_AUTHTOKEN or DBC_USERNAME and '
            'DBC_PASSWORD in the environment of the machine that runs '
            'the agent.'
        )

    # A request or a response carries the account details and the token;
    # neither may reach the log of an agent run.
    client.is_verbose = False
    return client


def _seconds(value):
    """An empty value keeps the client's own default: sixty seconds for
    an image, a hundred twenty for a token."""
    if value is None:
        return 0
    try:
        return max(0, int(float(value)))
    except (TypeError, ValueError):
        return 0


def solve_recaptcha_v2(sitekey, pageurl, timeout=0, client=None):
    """Solve reCAPTCHA v2 (type 4) and return the token.

    ``sitekey`` and ``pageurl`` must be the ones of the page the agent
    is on: the token is only accepted by the site that asked for it.
    """
    sitekey = str(sitekey or '').strip()
    pageurl = str(pageurl or '').strip()
    if not sitekey or not pageurl:
        raise RuntimeError(
            'DeathByCaptcha: sitekey and pageurl are required for '
            'reCAPTCHA v2.'
        )

    client = client or build_client()
    params = json.dumps({'googlekey': sitekey, 'pageurl': pageurl})
    captcha = client.decode(type=4, token_params=params,
                            timeout=_seconds(timeout))
    if not captcha or not captcha.get('text'):
        raise RuntimeError(
            'DeathByCaptcha returned no solution. Check the balance and '
            'the parameters, then run the agent again.'
        )
    return captcha['text']


def read_sitekey(page):
    """Read ``data-sitekey`` off the widget. Returns None when the page
    carries no widget, which is not an error: the agent may be on a page
    without a challenge."""
    for element in page.query_selector_all('[data-sitekey]'):
        sitekey = element.get_attribute('data-sitekey')
        if sitekey and sitekey.strip():
            return sitekey.strip()
    return None


def inject_token(page, token):
    """Write the token where the widget reads it. Returns False when the
    page has no response field, so the caller can report that instead of
    pretending the solve worked."""
    return bool(page.evaluate(INJECT_SCRIPT, token))


def submit(page, selector=None):
    """Submit the form around the widget. With a selector the page's own
    button is clicked; without one the first form is submitted through
    its ``requestSubmit``."""
    if selector:
        page.click(selector)
        return True
    return bool(page.evaluate(SUBMIT_SCRIPT))


def page_refused(page):
    """True when the page answered with the wording of a refused token."""
    body = page.evaluate(BODY_SCRIPT) or ''
    body = body.lower()
    return any(marker in body for marker in FAILURE_MARKERS)
