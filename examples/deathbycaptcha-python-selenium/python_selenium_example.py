"""Solve Google's reCAPTCHA v2 demo with Selenium 4 and DeathByCaptcha.

The page is Google's own reCAPTCHA demo, never a third party's site.
The token comes from DeathByCaptcha over HTTPS, is injected into the
page the way the widget expects it, and the result is confirmed with an
explicit ``WebDriverWait`` -- no ``time.sleep`` and no polling loop
written by hand.
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

try:
    import deathbycaptcha
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))
    import deathbycaptcha

load_dotenv(dotenv_path=Path(__file__).with_name('.env'))

CAPTCHA_URL = 'https://www.google.com/recaptcha/api2/demo'
TYPE_RECAPTCHA_V2 = 4

# The widget keeps its callback in a private structure; writing the
# textarea alone is enough for the demo form, but calling the callback
# is what marks the challenge as solved for the page's own script.
INJECT_TOKEN = """
const token = arguments[0];
const textarea = document.getElementById('g-recaptcha-response');
if (!textarea) return 'no-response-field';

textarea.style.display = 'block';
textarea.value = token;
textarea.innerHTML = token;
textarea.dispatchEvent(new Event('input', { bubbles: true }));
textarea.dispatchEvent(new Event('change', { bubbles: true }));

const clients = (window.___grecaptcha_cfg || {}).clients;
for (const key of Object.keys(clients || {})) {
  const client = clients[key];
  for (const name of Object.keys(client)) {
    const item = client[name];
    if (item && typeof item.callback === 'function') {
      item.callback(token);
      return 'callback';
    }
    if (item && item.W && typeof item.W.callback === 'function') {
      item.W.callback(token);
      return 'callback';
    }
  }
}
return 'textarea';
"""


def build_client():
    """HTTPS by default, credentials from the environment.

    Verbose stays off: it prints every request and response, and a
    response carries the token. Nothing about the account or the token
    belongs in a terminal or in a CI log.
    """
    authtoken = os.getenv('DBC_AUTHTOKEN')
    if authtoken:
        client = deathbycaptcha.HttpClient(None, None, authtoken)
    else:
        username = os.getenv('DBC_USERNAME')
        password = os.getenv('DBC_PASSWORD')
        if not username or not password:
            raise RuntimeError(
                'Set DBC_AUTHTOKEN or DBC_USERNAME and DBC_PASSWORD in '
                'the environment.'
            )
        client = deathbycaptcha.HttpClient(username, password)

    client.is_verbose = False
    return client


def solve(client, sitekey, page_url):
    """Ask DeathByCaptcha for a token; the client polls on its own."""
    token_params = json.dumps({'googlekey': sitekey, 'pageurl': page_url})
    captcha = client.decode(type=TYPE_RECAPTCHA_V2, token_params=token_params)
    if not captcha or not captcha.get('text'):
        raise RuntimeError(
            'DeathByCaptcha returned no solution. Check the balance and '
            'that the sitekey and the page URL are the ones the page uses.'
        )
    return captcha


def build_driver(browser, headless):
    if browser == 'chrome':
        options = webdriver.ChromeOptions()
        factory = webdriver.Chrome
    else:
        options = webdriver.FirefoxOptions()
        factory = webdriver.Firefox

    if headless:
        options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    return factory(options=options)


def main():
    is_github_actions = os.getenv('GITHUB_ACTIONS') == 'true'
    headless = is_github_actions or os.getenv('HEADLESS', '0') == '1'
    browser = os.getenv('BROWSER', 'firefox').lower().strip()
    # The demo page is heavier in a headless browser; give the page and
    # the widget the same generous timeout the CI run needs.
    wait_timeout = 30 if headless else 10

    client = build_client()
    print('Balance: %s US cents' % client.get_balance())

    with build_driver(browser, headless) as driver:
        driver.set_page_load_timeout(60)
        driver.get(CAPTCHA_URL)

        widget: WebElement = WebDriverWait(driver, wait_timeout).until(
            EC.presence_of_element_located((By.ID, 'recaptcha-demo'))
        )
        sitekey = widget.get_attribute('data-sitekey')

        captcha = solve(client, sitekey, CAPTCHA_URL)
        # Print the identifier and the size, never the token itself.
        print('Captcha %s solved, token length %d' % (
            captcha['captcha'], len(captcha['text'])))

        where = driver.execute_script(INJECT_TOKEN, captcha['text'])
        print('Token injected through the %s path' % where)

        driver.find_element(By.ID, 'recaptcha-demo-submit').click()
        success = WebDriverWait(driver, wait_timeout).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'recaptcha-success'))
        )
        print('SUCCESS: %s' % success.text)


if __name__ == '__main__':
    try:
        main()
    except Exception as err:
        # A sample that cannot prove the token worked must not exit
        # zero: CI would report a solve that never happened.
        print('FAILED: %s' % err)
        sys.exit(1)
