"""DeathByCaptcha functions for the Octoparse AI "Execute Python code" block.

Octoparse AI (the Windows RPA tool at octoparse.ai) runs *one* function
picked from the code of the block, passes the flow variables as its
arguments and stores the return value in a variable of the flow.

Turn on **Use local Python environment** in the block and point it at the
Python where this package is installed, otherwise the block runs on the
built-in runtime and ``import deathbycaptcha`` fails::

    pip install deathbycaptcha-official

Credentials come from the environment of the machine that runs Octoparse
AI (``DBC_AUTHTOKEN`` or ``DBC_USERNAME``/``DBC_PASSWORD``), never from
the code of the flow.

Scope: image CAPTCHAs (type 0) and the token types a browser page can
accept (reCAPTCHA v2 type 4, reCAPTCHA v3 type 5, Cloudflare Turnstile
type 12). Anything that needs JavaScript inside the page - the widget
itself - is wired in the flow, not here: see the README.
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
            "Octoparse AI."
        )

    # Never let a request or a response, which carries the account
    # details and the token, reach the log of a flow.
    client.is_verbose = False
    return client


def _seconds(value, default=0):
    """Octoparse may hand the value over as text; an empty value keeps
    the client's own default (sixty seconds for an image, a hundred
    twenty for a token)."""
    try:
        text = str(value).strip()
    except Exception:
        text = ""
    if not text:
        return default
    try:
        return max(0, int(float(text)))
    except (TypeError, ValueError):
        return default


def _text(captcha):
    if not captcha or not captcha.get("text"):
        raise RuntimeError(
            "DeathByCaptcha returned no solution. Check the balance and "
            "the type parameters, then run the flow again."
        )
    return captcha["text"]


def solve_image(image_path, timeout=0):
    """Solve an image CAPTCHA (type 0) from a file on disk.

    Put the path of a screenshot in ``image_path``: in Octoparse AI the
    usual source is the *Take screenshot of web page* command or a saved
    file. Returns the text to type into the answer field.
    """
    if not str(image_path or "").strip():
        raise RuntimeError(
            "DeathByCaptcha: image_path is empty. Take the screenshot "
            "first and pass the file it wrote."
        )
    client = _client()
    return _text(client.decode(str(image_path), _seconds(timeout)))


def solve_recaptcha_v2(sitekey, pageurl, timeout=0):
    """Solve reCAPTCHA v2 (type 4). Returns the token.

    ``sitekey`` and ``pageurl`` must be the ones of the page the flow is
    on: the token is only accepted by the site that asked for it.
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


def solve_recaptcha_v3(sitekey, pageurl, action="", min_score=0.0,
                       timeout=0):
    """Solve reCAPTCHA v3 (type 5). Returns the token.

    ``action`` and ``min_score`` must match what the site expects: a
    mismatch is a token the site rejects. Leave them empty to send
    neither.
    """
    sitekey = str(sitekey or "").strip()
    pageurl = str(pageurl or "").strip()
    if not sitekey or not pageurl:
        raise RuntimeError(
            "DeathByCaptcha: sitekey and pageurl are required for "
            "reCAPTCHA v3."
        )
    fields = {"googlekey": sitekey, "pageurl": pageurl}

    action = str(action or "").strip()
    if action:
        fields["action"] = action

    try:
        score = float(str(min_score).strip() or 0)
    except (TypeError, ValueError):
        score = 0.0
    if score > 0:
        fields["min_score"] = repr(score)

    client = _client()
    params = json.dumps(fields)
    return _text(client.decode(type=5, token_params=params,
                               timeout=_seconds(timeout)))


def solve_turnstile(sitekey, pageurl, timeout=0):
    """Solve Cloudflare Turnstile (type 12). Returns the token.

    The token is valid from the exit IP that solved it, so the machine
    that runs Octoparse AI has to be the one that sends the request the
    token is pasted into.
    """
    sitekey = str(sitekey or "").strip()
    pageurl = str(pageurl or "").strip()
    if not sitekey or not pageurl:
        raise RuntimeError(
            "DeathByCaptcha: sitekey and pageurl are required for "
            "Turnstile."
        )
    client = _client()
    params = json.dumps({"sitekey": sitekey, "pageurl": pageurl})
    return _text(client.decode(type=12, turnstile_params=params,
                               timeout=_seconds(timeout)))


def get_balance():
    """Account balance in US cents, the number the client returns.

    Useful as the first step of a flow: a run that checks its balance
    before a long extraction stops early instead of half way through.
    """
    return float(_client().get_balance())


def report(captcha_id):
    """Report a CAPTCHA that came back wrong. Returns "reported" or
    "not eligible"."""
    try:
        cid = int(str(captcha_id).strip())
    except (TypeError, ValueError):
        raise RuntimeError(
            "DeathByCaptcha: captcha_id must be the numeric id of the "
            "solution, for example the value of the 'captcha' field."
        )
    accepted = _client().report(cid)
    return "reported" if accepted else "not eligible"
