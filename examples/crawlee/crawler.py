"""Crawlee cookbook: solve the challenge from a navigation hook.

Crawlee runs two hooks around every navigation. The post-navigation
hook is the point its own documentation marks for CAPTCHA checks: the
page is loaded and the widget, if there is one, is in the DOM. This
example detects the widget there, asks DeathByCaptcha for a token,
hands it to the page and submits; the request handler then reads the
result and pushes it to the dataset.

The official client is synchronous, so the solve runs in a thread:
the crawler's event loop keeps serving the browser while the API
answers. The credentials never reach the page and the token is
returned as a value, so it stays out of the log.

    DBC_USERNAME=... DBC_PASSWORD=... python crawler.py
    # or: export DBC_AUTHTOKEN=...
"""

import asyncio
import sys

from crawlee.crawlers import (
    PlaywrightCrawler,
    PlaywrightCrawlingContext,
    PlaywrightPostNavCrawlingContext,
    PlaywrightPreNavCrawlingContext,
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

# One token per URL: a retried request injects the token it already
# bought instead of paying for the same solve twice.
SOLVED = {}


def build_crawler(headless=True, max_requests=1):
    """Build the crawler with the hooks of this example registered."""
    crawler = PlaywrightCrawler(
        max_requests_per_crawl=max_requests,
        # A failed solve must not burn the balance on three more
        # attempts: Crawlee retries three times by default.
        max_request_retries=1,
        headless=headless,
        browser_type="chromium",
        # The JavaScript crawler turns the Chromium sandbox off by
        # default and a CI container rarely has one: launch the same
        # way, or the browser does not start at all.
        browser_launch_options={"chromium_sandbox": False},
    )

    @crawler.pre_navigation_hook
    async def speed_up(context: PlaywrightPreNavCrawlingContext) -> None:
        # Keep the run fast by not fetching what the solve does not
        # need. The default patterns block images, styles and fonts;
        # the challenge script still loads.
        await context.block_requests()

    @crawler.post_navigation_hook
    async def solve_challenge(context: PlaywrightPostNavCrawlingContext) -> None:
        page = context.page
        widget = await page.query_selector("#recaptcha-demo")
        if widget is None:
            # No challenge on this page: nothing to solve, keep crawling.
            return

        sitekey = await widget.get_attribute("data-sitekey")
        pageurl = context.request.url
        token = SOLVED.get(pageurl)

        if token is None:
            context.log.info("Solving the challenge for %s", pageurl)
            # The client blocks while it polls: keep it off the event
            # loop so the crawler keeps serving the browser.
            token = await asyncio.to_thread(
                dbc.solve_recaptcha_v2, sitekey, pageurl
            )
            SOLVED[pageurl] = token

        await page.evaluate(INJECT_TOKEN, token)
        await page.click("#recaptcha-demo-submit")
        context.log.info("Token injected, form submitted")

    @crawler.router.default_handler
    async def request_handler(context: PlaywrightCrawlingContext) -> None:
        success = await context.page.wait_for_selector(
            ".recaptcha-success", timeout=30000
        )
        text = (await success.inner_text()).strip()

        # The token is never pushed, printed or logged: only the outcome.
        await context.push_data({
            "url": context.request.url,
            "verified": True,
            "result": text,
        })
        context.log.info("Verified %s", context.request.url)
        print("CRAWL_OK url=%s verified=true" % context.request.url)

    return crawler


async def main(urls=None, headless=True):
    """Run the crawl and return the items it pushed to the dataset."""
    crawler = build_crawler(headless=headless)
    await crawler.run(list(urls or [DEMO_URL]))
    data = await crawler.get_data()
    return data.items


if __name__ == "__main__":
    items = asyncio.run(main())
    if not items:
        print("CRAWL_EMPTY the crawler finished without a result",
              file=sys.stderr)
        sys.exit(1)
