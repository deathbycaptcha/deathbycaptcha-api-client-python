# Crawlee example

Solve CAPTCHAs from a [Crawlee](https://crawlee.dev/python) crawler
through DeathByCaptcha. The solve runs in a **navigation hook** — the
point Crawlee's own documentation marks for CAPTCHA checks — so the
crawler keeps its own rhythm: detect, solve, hand the token to the page,
keep crawling.

It is an example to copy, not a published package: nothing here is
installed on PyPI.

## Files

| File | What it is |
| --- | --- |
| `solver.py` | the solvers: plain functions over the official client, testable without a browser |
| `crawler.py` | the Crawlee cookbook: a `PlaywrightCrawler` with the hooks and the handler |
| `requirements.txt` | what the example needs besides this package |
| `README.md` | this file |

## How the hooks split the work

| Hook | What it does |
| --- | --- |
| `pre_navigation_hook` | `block_requests()` — the run does not fetch images, styles or fonts the solve does not need; the challenge script still loads |
| `post_navigation_hook` | the CAPTCHA walk: if `#recaptcha-demo` is on the page, read its `data-sitekey`, ask for a token, write it into the widget and submit |
| `request_handler` | waits for `.recaptcha-success`, pushes the outcome to the dataset and prints `CRAWL_OK` |

The token never reaches the log: it travels as a value from the solver
to `page.evaluate` and nothing else echoes it.

## Setup

```bash
pip install deathbycaptcha-official
pip install -r requirements.txt
export DBC_USERNAME=your_username
export DBC_PASSWORD=your_password
# or: export DBC_AUTHTOKEN=your_authtoken
```

The example needs **Python 3.10 or newer** (Crawlee's own requirement)
and Playwright's Chromium:

```bash
playwright install chromium
```

## Run

```bash
python crawler.py
```

The crawler writes its storage (datasets, request queues) under the
current working directory; point `CRAWLEE_STORAGE_DIR` somewhere else to
keep it out of a project.

## Version

The example runs on **Crawlee v1** (the Python line; the JavaScript
package versions itself separately). The Node counterpart of this
example lives in the Node client and runs on Crawlee v3.

## What the crawler does

1. Visits [Google's reCAPTCHA demo](https://www.google.com/recaptcha/api2/demo)
   — the vendor's own page, not a third party's production site.
2. The pre-navigation hook blocks the static assets.
3. The post-navigation hook reads the `data-sitekey` from the page
   instead of typing it in and calls
   `solver.solve_recaptcha_v2(sitekey, pageurl)` — in a thread, because
   the official client is synchronous and the crawler must keep serving
   the browser.
4. It writes the token into `#g-recaptcha-response` and calls the
   widget's callback — the same walk as the Selenium, Playwright and
   Scrapy examples in this repository.
5. Submits and waits for `.recaptcha-success`.

## The two balance guards

- **One token per URL.** The solved map is keyed by page: a retried
  request re-injects the token it already bought instead of paying for
  the same solve twice.
- **`max_request_retries=1`.** Crawlee retries failed requests three
  times by default; a failed solve must not burn the balance on three
  more attempts.

## Limits

- **QA on your own pages.** These crawls are for flows you are allowed
  to automate — staging, a demo, a page you own. See `RESPONSIBLE_USE.md`.
- **reCAPTCHA v3** needs the `action` and the `min_score` the site
  expects; a mismatch is a token the site refuses.
- **HTTP crawlers cannot inject.** `HttpCrawler` has no page: the token
  is handed to the site as a parameter or a header instead of written
  into the widget. This example uses `PlaywrightCrawler` because the
  widget walk is the part readers need to see.
- **Never print the token**: the solvers return it as a value and
  nothing else should echo it.

## Tests

```bash
python -m pytest tests/test_crawlee_solver.py -v      # no network
DBC_TEST_USERNAME=... DBC_TEST_PASSWORD=... python -m pytest tests/test_crawlee_integration.py -v
```

The unit tests replace the client with a mock. The integration test
runs the real crawler in a temporary directory against the live API,
checks that it pushed a verified result and fails if anything it prints
looks like a token. It skips itself when Crawlee or the credentials are
not in the environment.
