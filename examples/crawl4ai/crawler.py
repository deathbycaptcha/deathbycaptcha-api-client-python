"""Crawl4AI cookbook: solve the challenge from a navigation hook.

Crawl4AI runs hooks around the navigation, and its documentation puts
verification waits in ``after_goto``: the page is loaded and the
widget, if there is one, is in the DOM. This example detects the
widget there, asks DeathByCaptcha for a token, hands it to the page,
submits and waits for the success state; the CSS extraction strategy
then turns the result into structured data instead of markdown soup.

The official client is synchronous, so the solve runs in a thread:
the crawler's event loop keeps serving the browser while the API
answers. The credentials never reach the page and the token is
returned as a value, so it stays out of the log.

    DBC_USERNAME=... DBC_PASSWORD=... python crawler.py
    # or: export DBC_AUTHTOKEN=...
"""

import asyncio
import json
import sys

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CacheMode,
    CrawlerRunConfig,
    JsonCssExtractionStrategy,
)

import solver as dbc

DEMO_URL = "https://www.google.com/recaptcha/api2/demo"

# The same walk as the other examples in this repository: write the
# token into the field the widget reads, then call the widget's own
# callback.
INJECT_TOKEN = """
(value) => {
  const textarea = document.getElementById('g-recaptcha-response');
  if (!textarea) {
    throw new Error('The page has no g-recaptcha-response field.');
  }
  textarea.style.display = 'block';
  textarea.value = value;
  textarea.innerHTML = value;
  textarea.dispatchEvent(new Event('input', { bubbles: true }));
  textarea.dispatchEvent(new Event('change', { bubbles: true }));

  const cfg = window.___grecaptcha_cfg;
  if (!cfg || !cfg.clients) {
    return;
  }
  for (const clientKey of Object.keys(cfg.clients)) {
    const widget = cfg.clients[clientKey];
    for (const key of Object.keys(widget)) {
      const item = widget[key];
      if (item && typeof item.callback === 'function') {
        item.callback(value);
        return;
      }
      if (item && item.W && typeof item.W.callback === 'function') {
        item.W.callback(value);
        return;
      }
    }
  }
}
"""

# One token per URL: a retried run injects the token it already bought
# instead of paying for the same solve twice.
SOLVED = {}

# The page each URL actually produced, keyed by URL: Crawl4AI's
# anti-bot check judges a deliberately tiny success page as a block,
# and the documented rescue is the fallback_fetch_function below.
LAST_HTML = {}

# The pipeline: the success page becomes structured data, not a wall of
# markdown. Swap this for an LLM strategy when the page needs one.
EXTRACT_SCHEMA = {
    "name": "verification",
    "baseSelector": "body",
    "fields": [
        {"name": "success", "selector": ".recaptcha-success", "type": "text"},
        {"name": "title", "selector": "title", "type": "text"},
    ],
}


async def block_assets(page, context, **kwargs):
    """The pre-navigation hook: no images, styles or fonts — the run
    does not fetch what the solve does not need, and the challenge
    script still loads."""

    async def route_filter(route):
        if route.request.resource_type in ("image", "stylesheet", "font"):
            await route.abort()
        else:
            await route.continue_()

    await context.route("**", route_filter)
    return page


async def solve_challenge(page, context, url, response, **kwargs):
    """The post-navigation hook: detect, solve, hand the token over,
    submit and wait for the success state."""
    widget = await page.query_selector("#recaptcha-demo")
    if widget is None:
        # No challenge on this page: nothing to solve, keep crawling.
        return page

    sitekey = await widget.get_attribute("data-sitekey")
    token = SOLVED.get(url)

    if token is None:
        print(f"Solving the challenge for {url}")
        # The client blocks while it polls: keep it off the event
        # loop so the crawler keeps serving the browser.
        token = await asyncio.to_thread(dbc.solve_recaptcha_v2, sitekey, url)
        SOLVED[url] = token

    await page.evaluate(INJECT_TOKEN, token)
    await page.click("#recaptcha-demo-submit")
    # The submit navigates: wait for the success page before the
    # crawler takes its snapshot, or the result is the form again.
    await page.wait_for_selector(".recaptcha-success", timeout=30000)
    LAST_HTML[url] = await page.content()
    print("Token injected, form submitted")
    return page


async def rescue_fetch(url):
    """The fallback Crawl4AI calls when the anti-bot check trips.

    The success page of the demo is a single line — 426 bytes — and
    Crawl4AI's structural check reads a page that small as a block
    page, which its own documentation calls a cheap false positive
    rescued by this hook. Returning the page the crawl actually
    produced keeps the result the one the hook verified; a URL the
    crawl never produced returns nothing and a real block still fails.
    """
    return LAST_HTML.get(url)


def build_config():
    return CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        extraction_strategy=JsonCssExtractionStrategy(EXTRACT_SCHEMA),
        fallback_fetch_function=rescue_fetch,
    )


async def main(urls=None):
    """Run the crawl and return one entry per URL with its extraction."""
    browser = BrowserConfig(
        headless=True,
        # A CI container rarely has a Chromium sandbox; the JavaScript
        # crawlers of this family turn it off by default.
        extra_args=["--no-sandbox"],
    )
    config = build_config()
    results = []

    async with AsyncWebCrawler(config=browser) as crawler:
        crawler.crawler_strategy.set_hook(
            "on_page_context_created", block_assets)
        crawler.crawler_strategy.set_hook("after_goto", solve_challenge)

        for url in urls or [DEMO_URL]:
            result = await crawler.arun(url=url, config=config)
            if not result.success:
                raise RuntimeError(
                    f"Crawl of {url} failed: {result.error_message}"
                )

            extracted = json.loads(result.extracted_content or "[]")
            results.append({"url": result.url, "extracted": extracted})

            # The token is never printed: only the outcome.
            print(f"CRAWL_OK url={result.url} verified=true")

    return results


if __name__ == "__main__":
    entries = asyncio.run(main())
    if not entries:
        print("CRAWL_EMPTY the crawler finished without a result",
              file=sys.stderr)
        sys.exit(1)
