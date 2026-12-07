"""DeathByCaptcha keywords for Robot Framework.

A Robot Framework library over the official client. The public methods
become keywords without a single Robot import here, so the module is
testable without Robot Framework installed and the suite needs no
wrapper::

    Library    DeathByCaptcha.py

Credentials come from the environment of the machine that runs the
suite (``DBC_AUTHTOKEN`` or ``DBC_USERNAME``/``DBC_PASSWORD``), never
from the ``.robot`` file. The token is returned as a value and never
printed.
"""

import json
import os

import deathbycaptcha


class DeathByCaptcha:
    """Keywords that talk to the DeathByCaptcha API."""

    def __init__(self, username=None, password=None, authtoken=None):
        # Library arguments from the Library line; the environment is
        # the default, so an empty line keeps working.
        self._username = username
        self._password = password
        self._authtoken = authtoken

    def _client(self):
        """Build a client from the arguments or the environment.
        Verbose stays off: a request or a response carries the account
        details and the token, and neither may reach the log of a
        suite."""
        username = self._username or os.getenv("DBC_USERNAME")
        password = self._password or os.getenv("DBC_PASSWORD")
        authtoken = self._authtoken or os.getenv("DBC_AUTHTOKEN")

        if authtoken:
            client = deathbycaptcha.HttpClient(None, None, authtoken)
        elif username and password:
            client = deathbycaptcha.HttpClient(username, password)
        else:
            raise RuntimeError(
                "DeathByCaptcha: set DBC_AUTHTOKEN or DBC_USERNAME and "
                "DBC_PASSWORD in the environment of the machine that "
                "runs the suite."
            )

        client.is_verbose = False
        return client

    @staticmethod
    def _seconds(value):
        """An empty value keeps the client's own default (sixty
        seconds for an image, a hundred twenty for a token)."""
        if value in (None, ""):
            return 0
        try:
            return max(0, int(float(value)))
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def _text(captcha):
        if not captcha or not captcha.get("text"):
            raise RuntimeError(
                "DeathByCaptcha returned no solution. Check the balance "
                "and the type parameters, then run the suite again."
            )
        return captcha["text"]

    def solve_image(self, image_path, timeout=0):
        """Solve an image CAPTCHA (type 0) from a file on disk.

        Put the path of a screenshot or a saved file in ``image_path``
        and type the returned text into the answer field.
        """
        image_path = str(image_path or "").strip()
        if not image_path:
            raise RuntimeError(
                "DeathByCaptcha: image_path is empty. Take the "
                "screenshot first and pass the file it wrote."
            )
        return self._text(self._client().decode(image_path,
                                                self._seconds(timeout)))

    def solve_recaptcha_v2(self, sitekey, pageurl, timeout=0):
        """Solve reCAPTCHA v2 (type 4). Returns the token.

        ``sitekey`` and ``pageurl`` must be the ones of the page the
        suite is on: the token is only accepted by the site that asked
        for it.
        """
        sitekey = str(sitekey or "").strip()
        pageurl = str(pageurl or "").strip()
        if not sitekey or not pageurl:
            raise RuntimeError(
                "DeathByCaptcha: sitekey and pageurl are required for "
                "reCAPTCHA v2."
            )
        params = json.dumps({"googlekey": sitekey, "pageurl": pageurl})
        return self._text(self._client().decode(
            type=4, token_params=params, timeout=self._seconds(timeout)))

    def solve_recaptcha_v3(self, sitekey, pageurl, action="", min_score=0,
                           timeout=0):
        """Solve reCAPTCHA v3 (type 5). Returns the token.

        ``action`` and ``min_score`` have to be the ones the site
        expects, or the site refuses the token.
        """
        sitekey = str(sitekey or "").strip()
        pageurl = str(pageurl or "").strip()
        if not sitekey or not pageurl:
            raise RuntimeError(
                "DeathByCaptcha: sitekey and pageurl are required for "
                "reCAPTCHA v3."
            )
        fields = {"googlekey": sitekey, "pageurl": pageurl}
        if str(action or "").strip():
            fields["action"] = str(action).strip()
        try:
            score = float(min_score or 0)
        except (TypeError, ValueError):
            score = 0.0
        if score > 0:
            fields["min_score"] = score
        return self._text(self._client().decode(
            type=5, token_params=json.dumps(fields),
            timeout=self._seconds(timeout)))

    def solve_turnstile(self, sitekey, pageurl, timeout=0):
        """Solve Cloudflare Turnstile (type 12). Returns the token."""
        sitekey = str(sitekey or "").strip()
        pageurl = str(pageurl or "").strip()
        if not sitekey or not pageurl:
            raise RuntimeError(
                "DeathByCaptcha: sitekey and pageurl are required for "
                "Turnstile."
            )
        params = json.dumps({"sitekey": sitekey, "pageurl": pageurl})
        return self._text(self._client().decode(
            type=12, turnstile_params=params,
            timeout=self._seconds(timeout)))

    def get_balance(self):
        """Account balance in US cents."""
        value = self._client().get_balance()
        if value is None:
            raise RuntimeError(
                "DeathByCaptcha did not return a balance. Check the "
                "credentials."
            )
        return int(value)
