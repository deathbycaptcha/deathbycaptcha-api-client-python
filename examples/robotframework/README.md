# Robot Framework example

Solve CAPTCHAs from a [Robot Framework](https://robotframework.org/)
suite through DeathByCaptcha. The integration is a **library of
keywords**: the public methods of `DeathByCaptcha.py` become keywords
without a single Robot import in the file, so a suite can ask for a
solution and the module stays testable without Robot installed.

It is an example to copy, not a published package: nothing here is
installed on PyPI.

## Files

| File | What it is |
| --- | --- |
| `DeathByCaptcha.py` | the library: the keywords that talk to the official client |
| `inject.js` | the token walk — the same script as the other examples of this family |
| `demo.robot` | a suite with two cases: an image without a browser, and the reCAPTCHA demo with SeleniumLibrary |
| `requirements.txt` | what the example needs besides this package |
| `README.md` | this file |

## The keywords

| Keyword | Type | Returns |
| --- | --- | --- |
| `Solve Image    ${path}` | 0 | the text to type |
| `Solve Recaptcha V2    ${sitekey}    ${pageurl}` | 4 | the token |
| `Solve Recaptcha V3    ${sitekey}    ${pageurl}    action=login    min_score=0.6` | 5 | the token |
| `Solve Turnstile    ${sitekey}    ${pageurl}` | 12 | the token |
| `Get Balance` | — | balance in US cents |

`sitekey` and `pageurl` have to be the ones of the page the suite is
on: the service answers a token for the pair it is given, and the site
rejects it for any other. An optional `timeout` in seconds can be
passed as a named argument; an empty value keeps the client's own
default.

## Setup

```bash
pip install deathbycaptcha-official
pip install -r requirements.txt
export DBC_USERNAME=your_username
export DBC_PASSWORD=your_password
# or: export DBC_AUTHTOKEN=your_authtoken
```

The library also accepts the credentials as library arguments —
`Library    DeathByCaptcha.py    arg-user    arg-pass` — but the
environment keeps them out of the `.robot` file.

## Run

```bash
robot demo.robot
```

The suite runs on `headlesschrome`; the two `add_argument` flags are
what a CI container needs (see the sandbox note below).

## The token and the log

The demo sets the log level to **WARN** on purpose:

```robotframework
Suite Setup       Set Log Level    WARN
```

SeleniumLibrary logs the JavaScript arguments at INFO — and the
argument here is the token. At WARN the message never reaches
`log.html`, the same way the drivers of the other examples in this
family are kept out of their logs. Robot's `output.xml` records the
assignment messages too; the integration test scans the console,
`output.xml` and `log.html` for anything that looks like a token and
fails if one appears.

## The two balance guards

- **One token per URL.** The suite solves once and injects once; a
  re-run of the suite buys a new token, but nothing inside a run
  retries silently.
- **The library never retries by itself.** A failed solve raises a
  `RuntimeError` with the reason, and Robot fails the test: a failed
  solve must not burn the balance on attempts nobody sees.

## What the demo does

1. **Case one, no browser:** uploads `../images/normal.jpg` with
   `Solve Image` and asserts the text came back.
2. **Case two** visits
   [Google's reCAPTCHA demo](https://www.google.com/recaptcha/api2/demo)
   — the vendor's own page, not a third party's production site:
   - `Open Browser` on `headlesschrome`;
   - `Get Element Attribute` reads the `data-sitekey` from the page
     instead of typing it in;
   - `Solve Recaptcha V2` asks for a token;
   - `Execute Javascript    inject.js    ARGUMENTS    ${token}` writes
     it into `#g-recaptcha-response` and calls the widget's callback —
     the same walk as the Playwright, Puppeteer, Cypress, WebdriverIO,
     Crawlee and Crawl4AI samples across the two clients;
   - clicks the submit button and waits for `.recaptcha-success`.

## The sandbox that stops CI

SeleniumLibrary's `headlesschrome` adds `--headless=new`; on a CI
container the Chromium sandbox usually has nowhere to go, so the demo
adds `--no-sandbox` and `--disable-dev-shm-usage`:

```robotframework
Open Browser    ${DEMO_URL}    browser=headlesschrome    options=add_argument('--no-sandbox');add_argument('--disable-dev-shm-usage')
```

If your own runner has a working sandbox, delete the flags and keep
the protection. Note that SeleniumLibrary options are `add_argument`
calls separated by `;` — a raw `--flag=value` string is not parsed.

## Limits

- **QA on your own pages.** These suites are for flows you are allowed
  to automate — staging, a demo, a page you own. See `RESPONSIBLE_USE.md`.
- **reCAPTCHA v3** needs the `action` and the `min_score` the site
  expects; a mismatch is a token the site refuses.
- **The token is bound to the exit IP**: the solve runs on the machine
  that runs the suite, so the browser must leave through the same
  address — or pass the same `proxy` and `proxytype` in the parameters.
- **Never print the token**: the keywords return it as a value and
  nothing else should echo it.

## Tests

```bash
python -m pytest tests/test_robotframework_library.py -v      # no network
DBC_TEST_USERNAME=... DBC_TEST_PASSWORD=... python -m pytest tests/test_robotframework_integration.py -v
```

The unit tests replace the client with a mock. The integration test
runs the real demo suite with the real Robot runner against the live
API, checks that both cases passed and fails if the console,
`output.xml` or `log.html` carries anything that looks like a token. It
skips itself when Robot Framework or the credentials are not in the
environment.
