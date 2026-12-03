"""DeathByCaptcha solvers for the Crawlee example.

Plain functions over the official client, so the crawler hooks stay
readable and the solvers can be tested without a browser. Credentials
come from the environment of the machine that runs the crawler
(``DBC_AUTHTOKEN`` or ``DBC_USERNAME``/``DBC_PASSWORD``), never from the
code of the crawl.

The token is never logged: it is returned as a value and nothing here
prints it.
"""

import json
import os

import deathbycaptcha


def _client():
    """Build a client from the environment. Verbose stays off."""
    authtoken = os.getenv("DBC_AUTHTOKEN") or None
    username = os.getenv("DBC_USERNAME") or None
    password = os.getenv("DBC_PASSWORD") or None

    if authtoken:
        client = deathbycaptcha.HttpClient(None, None, authtoken)
    elif username and password:
        client = deathbycaptcha.HttpClient(username, password)
    else:
        raise RuntimeError(
            "DeathByCaptcha: set DBC_AUTHTOKEN or DBC_USERNAME and "
            "DBC_PASSWORD in the environment of the machine that runs "
            "the crawler."
        )

    # Never let a request or a response, which carries the account
    # details and the token, reach the log of a crawl.
    client.is_verbose = False
    return client


def _seconds(value):
    """An empty value keeps the client's own default (sixty seconds for
    an image, a hundred twenty for a token)."""
    if value is None:
        return 0
    try:
        return max(0, int(float(value)))
    except (TypeError, ValueError):
        return 0


def _text(captcha):
    if not captcha or not captcha.get("text"):
        raise RuntimeError(
            "DeathByCaptcha returned no solution. Check the balance and "
            "the type parameters, then run the crawler again."
        )
    return captcha["text"]


def solve_recaptcha_v2(sitekey, pageurl, timeout=0):
    """Solve reCAPTCHA v2 (type 4). Returns the token.

    ``sitekey`` and ``pageurl`` must be the ones of the page the crawler
    is on: the token is only accepted by the site that asked for it.
    """
    sitekey = str(sitekey or "").strip()
    pageurl = str(pageurl or "").strip()
    if not sitekey or not pageurl:
        raise RuntimeError(
            "DeathByCaptcha: sitekey and pageurl are required for "
            "reCAPTCHA v2."
        )
    client = _client()
    params = json.dumps({"googlekey": sitekey, "pageurl": pageurl})
    return _text(client.decode(type=4, token_params=params,
                               timeout=_seconds(timeout)))


def balance():
    """Account balance in US cents."""
    value = _client().get_balance()
    if value is None:
        raise RuntimeError(
            "DeathByCaptcha did not return a balance. Check the credentials."
        )
    return value
