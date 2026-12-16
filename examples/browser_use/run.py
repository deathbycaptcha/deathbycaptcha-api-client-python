#!/usr/bin/env python3
"""Runs the solve-and-inject half of the Browser-Use example.

Browser-Use drives a page with a model. This runner drives the same
functions with Playwright alone, so the part that decides the outcome —
read the sitekey, solve type 4, write the token, submit — is proven
without a key and without a model. The agent block that wraps them is in
the README and in ``action.py``.

The default target is Google's reCAPTCHA v2 demo, the page the vendor
publishes for exactly this. Exit code zero only when the page shows its
success element and no failure wording.
"""

import argparse
import os
import sys
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

try:
    import deathbycaptcha  # noqa: F401
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))

from solver import (  # noqa: E402
    inject_token,
    page_refused,
    read_sitekey,
    solve_recaptcha_v2,
    submit,
)

DEFAULT_URL = 'https://www.google.com/recaptcha/api2/demo'
DEFAULT_SUBMIT = '#recaptcha-demo-submit'
DEFAULT_SUCCESS = '.recaptcha-success'


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description='Solve and inject a reCAPTCHA v2 token with '
                    'Playwright, the half Browser-Use reuses.')
    parser.add_argument('--url', default=os.getenv('DBC_DEMO_URL', DEFAULT_URL),
                        help='page with the widget (default: the vendor demo)')
    parser.add_argument('--submit-selector', default=DEFAULT_SUBMIT,
                        help='button that submits the form')
    parser.add_argument('--success-selector', default=DEFAULT_SUCCESS,
                        help='element the page shows after accepting the token')
    parser.add_argument('--timeout', type=int, default=0,
                        help='solve timeout in seconds (0 keeps the client default)')
    parser.add_argument('--headed', action='store_true',
                        help='show the browser window')
    return parser.parse_args(argv)


def run(url, submit_selector=DEFAULT_SUBMIT, success_selector=DEFAULT_SUCCESS,
        timeout=0, headless=True):
    """Return True when the page accepted the token. The token is never
    printed."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless)
        page = browser.new_page()
        try:
            page.goto(url, wait_until='domcontentloaded', timeout=60000)
            page.wait_for_selector('[data-sitekey]', timeout=30000)

            sitekey = read_sitekey(page)
            if not sitekey:
                raise RuntimeError('The page carries no data-sitekey.')

            token = solve_recaptcha_v2(sitekey, url, timeout=timeout)
            print('Token received (%d characters)' % len(token))

            if not inject_token(page, token):
                raise RuntimeError('The page has no g-recaptcha-response field.')

            submit(page, submit_selector)

            accepted = False
            if success_selector:
                try:
                    page.wait_for_selector(success_selector, timeout=15000)
                    accepted = True
                except PlaywrightTimeout:
                    accepted = False
            refused = page_refused(page)
            return accepted and not refused
        finally:
            browser.close()


def main(argv=None):
    args = parse_args(argv)
    try:
        ok = run(args.url, args.submit_selector, args.success_selector,
                 args.timeout, headless=not args.headed)
    except Exception as error:  # noqa: BLE001 - the CLI reports, never raises
        print('Error: %s' % error)
        return 1
    if ok:
        print('The page accepted the token.')
        return 0
    print('The page did not confirm the submission.')
    return 1


if __name__ == '__main__':
    sys.exit(main())
