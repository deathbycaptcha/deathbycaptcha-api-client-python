# Browser-Use example

Solve reCAPTCHA v2 from a [Browser-Use](https://browser-use.com) agent
through DeathByCaptcha. The action is registered on the agent's
controller: when the model reaches a page with a widget it calls
`solve_recaptcha_v2`, the token is solved and written into the form in
the same call, and the model reads back a sentence without the token and
goes on with its task instead of looping on the challenge.

It is an example to copy, not a published package: nothing here is
installed on PyPI.

## Files

| File | What it is |
| --- | --- |
| `solver.py` | the solvers: plain functions over the official client, testable without a browser or an agent |
| `action.py` | the Browser-Use controller action; imports `browser_use` lazily |
| `run.py` | the Playwright runner for the tested half — no model, no key |
| `requirements.txt` | what the example needs besides this package |
| `README.md` | this file |

## What is tested and what needs your key

The split is deliberate, the same way the Crawl4AI guide documents its
LLM strategies without spending on a model:

- **Tested here, live**: reading the sitekey off the page, solving type
  4, writing the token into `#g-recaptcha-response`, firing the events
  and the widget callback, submitting the form and checking that the
  page accepted it. `run.py` and the integration test drive it with
  Playwright against Google's own demo page; CI runs it with the
  DeathByCaptcha credentials, no other secret.
- **Documented, needs your model key**: the agent loop in
  `action.py`/`build_controller()`. The registration is checked against
  browser-use 0.13.14 (the action appears in the controller's registry);
  the run itself needs an LLM key and is not in CI.

## Setup

```bash
pip install deathbycaptcha-official
pip install -r requirements.txt
python -m playwright install chromium   # for run.py and the live test
export DBC_USERNAME=your_username
export DBC_PASSWORD=your_password
# or: export DBC_AUTHTOKEN=your_authtoken
```

The agent half needs **Python 3.11 or newer** (browser-use's own
requirement).

## Run the tested half

```bash
python run.py
```

It opens Google's reCAPTCHA v2 demo (the vendor's own page, not a third
party's production site), solves it, submits and exits zero only when
the demo shows `.recaptcha-success` and no refusal wording. The token is
never printed.

## Wire the action into an agent

```python
import asyncio

from browser_use import Agent, Browser
from browser_use.llm import ChatOpenAI

from action import build_controller


async def main():
    controller = build_controller()
    browser = Browser(headless=True)
    agent = Agent(
        task='Open https://www.google.com/recaptcha/api2/demo, solve the '
             'reCAPTCHA and click Submit',
        llm=ChatOpenAI(model='gpt-4.1-mini'),
        browser=browser,
        controller=controller,
    )
    history = await agent.run(max_steps=10)
    print(history.final_result())


asyncio.run(main())
```

The controller registers one action, `solve_recaptcha_v2`. Its
description is what the model sees; the action itself receives the
injected `browser_session`, reads `data-sitekey` and the page URL off
the current page, calls the same `solver.solve_recaptcha_v2`, writes the
token with `page.evaluate(INJECT_SCRIPT, token)` and submits.

Why the action does the whole thing: every action result stays in the
model's conversation. Returning the token as text would put it in the
prompt, the transcript and any log that records them; the action returns
only a sentence such as "The reCAPTCHA v2 token was written into the form
and submitted." The token is an argument of `page.evaluate`, never source
code and never a result.

### browser-use 1.0

The example pins `browser-use>=0.13,<1`. Version 1.0 removed the
injection of `browser_session` into actions: an action receives only
the arguments the model passes and the model drives the browser itself
with Python. In that version the token would have to travel back to the
model to be written into the field. If you are on 1.0, keep the solve
in a tool and have the model inject the value in its own code only if
your threat model accepts the token in the model's context; otherwise
pin 0.13 as the example does.

## The IP rule

reCAPTCHA tokens are bound to the page URL and the address that solved
them. The example is a plain reCAPTCHA v2 token (not a Turnstile or
WAF challenge), so no proxy is required for the demo; for an IP-bound
challenge pass the same proxy to the browser and to the service. Do not
send a token solved from another address.

## Limitations

- The widget must be **reCAPTCHA v2** (`data-sitekey` on the page,
  `#g-recaptcha-response` in the form). v3 and Turnstile have their own
  `*_params` keys in the client README; the same action shape applies.
- The demo page is the vendor's; on your own site the site's own success
  check decides, so read the page after the action (the message says so).
- One solve per action call: there is no retry loop inside the action;
  the agent can call it again if the page reports a refusal.
