# Solve reCAPTCHA v2 in Selenium with DeathByCaptcha

A Selenium 4 sample that sends Google's reCAPTCHA v2 demo to
DeathByCaptcha and injects the token back into the page. It is the
runnable companion of the guide *How to Solve CAPTCHAs in Selenium with
DeathByCaptcha* in the DBC blog.

## What this sample does

- Opens Google's reCAPTCHA v2 demo page (never a third party's site)
- Extracts `data-sitekey` with an explicit `WebDriverWait`
- Requests a token from DeathByCaptcha (`type=4`) over HTTPS
- Injects the token the way the widget expects it: the response field,
  the `input` and `change` events, and the widget's own callback
- Waits for the page's success element with `WebDriverWait` — no
  `time.sleep`, no hand-written polling

## The rules the sample follows

- **HTTPS by default.** It uses `HttpClient`; the socket API is
  plain TCP and stays opt-in in the client, not here.
- **Verbose stays off.** `is_verbose = True` prints every request and
  response, and a response carries the token: the sample prints the
  captcha identifier and the token length, never the token.
- **A failure exits non-zero.** CI must not report a solve that never
  happened.

## Files

- `python_selenium_example.py` — the runnable sample
- `.env.example` — credentials template
- `requirements.txt` — Selenium-specific dependencies

## Prerequisites

- Python virtual environment active
- This package installed (`pip install -e .`)
- Browser and driver: Firefox with `geckodriver`, or Chrome with
  `chromedriver` (Selenium Manager downloads the driver when it is
  missing)

## Setup

From the repository root:

```bash
pip install -e .
pip install -r examples/deathbycaptcha-python-selenium/requirements.txt
cp examples/deathbycaptcha-python-selenium/.env.example examples/deathbycaptcha-python-selenium/.env
```

Edit `.env` and set either the account pair or an authtoken:

```dotenv
DBC_USERNAME=your_username
DBC_PASSWORD=your_password
# or, instead of the pair:
# DBC_AUTHTOKEN=your_authtoken
```

## Run

```bash
cd examples/deathbycaptcha-python-selenium
python python_selenium_example.py
```

Optional environment variables:

- `BROWSER=firefox|chrome` (default: `firefox`)
- `HEADLESS=1` forces headless mode locally

```bash
BROWSER=chrome HEADLESS=1 python python_selenium_example.py
```

## Notes

- This is a functional sample for testing and integration workflows.
- Never commit real credentials in `.env`.
- If the demo page changes its element ids, the sample fails loudly
  instead of reporting a false success.
