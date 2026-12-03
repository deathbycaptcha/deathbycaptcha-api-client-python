# Crawl4AI example

Solve CAPTCHAs from a [Crawl4AI](https://docs.crawl4ai.com) crawl through
DeathByCaptcha. The solve runs in a **navigation hook** — `after_goto`,
the point Crawl4AI's own documentation marks for verification waits — so
the crawler keeps its own rhythm: detect, solve, hand the token to the
page, extract.

It is an example to copy, not a published package: nothing here is
installed on PyPI.

## Files

| File | What it is |
| --- | --- |
| `solver.py` | the solvers: plain functions over the official client, testable without a browser |
| `crawler.py` | the Crawl4AI cookbook: hooks, the token walk and a CSS extraction strategy |
| `requirements.txt` | what the example needs besides this package |
| `README.md` | this file |

## How the hooks split the work

| Hook | What it does |
| --- | --- |
| `on_page_context_created` | route blocking — no images, styles or fonts; the challenge script still loads |
| `after_goto` | the CAPTCHA walk: if `#recaptcha-demo` is on the page, read its `data-sitekey`, ask for a token, write it into the widget, submit and wait for `.recaptcha-success` |
| extraction strategy | `JsonCssExtractionStrategy` turns the success page into structured data instead of markdown soup |

The token never reaches the log: it travels as a value from the solver
to `page.evaluate` and nothing else echoes it.

## Setup

```bash
pip install deathbycaptcha-official
pip install -r requirements.txt
crawl4ai-setup                      # installs the browser, once
export DBC_USERNAME=your_username
export DBC_PASSWORD=your_password
# or: export DBC_AUTHTOKEN=your_authtoken
```

The example needs **Python 3.10 or newer** (Crawl4AI's own requirement).

## Run

```bash
python crawler.py
```

## What the crawl does

1. Visits [Google's reCAPTCHA demo](https://www.google.com/recaptcha/api2/demo)
   — the vendor's own page, not a third party's production site.
2. The `on_page_context_created` hook blocks the static assets.
3. The `after_goto` hook reads the `data-sitekey` from the page
   instead of typing it in and calls
   `solver.solve_recaptcha_v2(sitekey, pageurl)` — in a thread, because
   the official client is synchronous and the crawler must keep serving
   the browser.
4. It writes the token into `#g-recaptcha-response` and calls the
   widget's callback — the same walk as the Selenium, Playwright and
   Crawlee examples in this repository.
5. Submits, waits for `.recaptcha-success` and lets the CSS strategy
   extract the result as JSON.

## The two balance guards

- **One token per URL.** The solved map is keyed by page: a retried
  run re-injects the token it already bought instead of paying for the
  same solve twice.
- **The example never retries silently.** `arun` returns a failed
  result and the script raises: a failed solve must not burn the
  balance on attempts nobody sees.

## The sandbox that stops CI

Crawl4AI launches Chromium with the sandbox **on**, which a CI
container rarely supports. The example turns it off, the same way the
JavaScript crawlers of this family do:

```python
extra_args=["--no-sandbox"],
```

If your own runner has a working sandbox, delete the line and keep the
protection.

## The tiny page that looks like a block

The success page of the demo is a single line — 426 bytes — and
Crawl4AI's anti-bot check reads a page that small as a block page:
*"Structural: minimal_text, no_content_elements"*. The crawl solved,
submitted and extracted correctly and still came back `success=False`.

Crawl4AI's own documentation calls this a cheap false positive and
points at the rescue: `fallback_fetch_function`. The example returns
the page the crawl actually produced, keyed by URL —

```python
async def rescue_fetch(url):
    return LAST_HTML.get(url)
```

A URL the crawl never produced returns nothing, so a real block still
fails the way it should.

## The LLM half of the pipeline

Crawl4AI is built for AI extraction: this example ships the CSS
strategy because it needs no API key and runs in the tests. The LLM
strategies slot into the same `CrawlerRunConfig(extraction_strategy=...)`
position — see the [LLM strategies](https://docs.crawl4ai.com/extraction/llm-strategies/)
of the Crawl4AI documentation when the page needs reasoning instead of
selectors. The CAPTCHA walk does not change: the hook still hands the
page over solved, and the strategy still reads it afterwards.

## Limits

- **QA on your own pages.** These crawls are for flows you are allowed
  to automate — staging, a demo, a page you own. See `RESPONSIBLE_USE.md`.
- **reCAPTCHA v3** needs the `action` and the `min_score` the site
  expects; a mismatch is a token the site refuses.
- **The token is bound to the exit IP**: the solve runs on the machine
  that runs the crawl, so the crawl must leave through the same address
  — or pass the same `proxy` and `proxytype` in the parameters.
- **Never print the token**: the solvers return it as a value and
  nothing else should echo it.

## Tests

```bash
python -m pytest tests/test_crawl4ai_solver.py -v      # no network
DBC_TEST_USERNAME=... DBC_TEST_PASSWORD=... python -m pytest tests/test_crawl4ai_integration.py -v
```

The unit tests replace the client with a mock. The integration test
runs the real crawler against the live API, checks that it extracted
the verification and fails if anything it prints looks like a token. It
skips itself when Crawl4AI or the credentials are not in the
environment.
