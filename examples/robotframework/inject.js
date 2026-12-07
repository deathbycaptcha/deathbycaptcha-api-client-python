// The same walk as the Playwright, Puppeteer, Cypress, WebdriverIO,
// Crawlee and Crawl4AI samples in this family of repositories: write
// the token into the field the widget reads, then call the widget's
// own callback. The token arrives as arguments[0] from Selenium
// Library's Execute Javascript.
const value = arguments[0];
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
if (cfg && cfg.clients) {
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
