# DeathByCaptcha for Octoparse AI

Functions for the **Execute Python code** block of Octoparse AI, plus the
same two calls spelled out as **Send HTTP Request** commands for a flow
that does not want a Python environment.

It is an example to copy, not a published package. Nothing here is
installed by Octoparse: you paste the code into the block.

## Which Octoparse

Octopus Data ships two products and they do not have the same commands:

| | Octoparse AI (octoparse.ai) | Octoparse (octoparse.com) |
| --- | --- | --- |
| What | Windows RPA tool | Visual web scraper |
| `Execute Python code` | yes | no |
| `Send HTTP Request` | yes | no |
| Built-in CAPTCHA | Character, Slider, Rotation, Text Click, Drawing Path, General Text Recognition | `Solve CAPTCHA` step: image, reCAPTCHA v2/v3, Cloudflare |

This guide is for **Octoparse AI**, the one with the code blocks. The
visual scraper has no code to paste: for it, either use its own `Solve
CAPTCHA` step or solve here and hand the session over with the *Use
cookie* option of the *Go to Web Page* step.

## Files

- `octoparse_block.py` — the functions the block runs.
- `requirements.txt` — what the local Python environment needs.
- `tests/../../tests/test_octoparse_block.py` — unit tests, no network.
- `tests/../../tests/test_octoparse_integration.py` — one live solve.

## Install

Octoparse AI runs the code on the Python installed on the Windows
machine, so the package has to be there:

```bash
pip install deathbycaptcha-official
```

From this repository instead:

```bash
pip install -e .
pip install -r examples/octoparse/requirements.txt
```

Keep `octoparse_block.py` in a folder you can point at; the block pastes
its contents, it does not import a path.

## Credentials

The machine that runs Octoparse AI needs the account in its environment,
as **user** environment variables:

```
DBC_AUTHTOKEN=your_authtoken
```

or

```
DBC_USERNAME=your_username
DBC_PASSWORD=your_password
```

Never in the code of the flow, never in a screenshot of it. The block
reads them from the environment and keeps verbose off, so neither the
account nor a token is written to the log of the run.

## Add the block

1. Add command → **Others** → **Execute Python code**.
2. **Python code**: paste the contents of `octoparse_block.py`.
3. **Use local Python environment**: `True`, auto detect (or the path of
   the Python where the package is installed). Left at `False` the block
   runs on the built-in runtime and `import deathbycaptcha` fails.
4. **Function to execute**: pick the one the step needs.
5. **Function arguments**: the flow variables, in order.
6. **Store result into**: the variable the next command reads.
7. **On error**: *Retry command* once. The API answers `503` when it is
   busy; a retry is cheaper than failing a run that is an hour in.

| Function | Type | Arguments | Returns |
| --- | --- | --- | --- |
| `solve_image` | 0 | `image_path`, `timeout` | the text to type |
| `solve_recaptcha_v2` | 4 | `sitekey`, `pageurl`, `timeout` | the token |
| `solve_recaptcha_v3` | 5 | `sitekey`, `pageurl`, `action`, `min_score`, `timeout` | the token |
| `solve_turnstile` | 12 | `sitekey`, `pageurl`, `timeout` | the token |
| `get_balance` | — | nothing | balance in US cents |
| `report` | — | `captcha_id` | `reported` or `not eligible` |

`timeout` is in seconds and is optional: an empty value keeps the
client's own default, sixty seconds for an image and a hundred twenty
for a token. The block never shortens a timeout by itself.

## Flow A: an image CAPTCHA

The shape that needs no JavaScript in the page:

1. **Take screenshot of web page** (or of the CAPTCHA element) → `{shot}`.
2. **Execute Python code** → `solve_image({shot})` → `{answer}`.
3. **Fill text field on web page**, the answer field ← `{answer}`.
4. **Click element on web page**, the submit button.
5. **If web page contains** the error text → retry from step 1, up to a
   fixed number of attempts. A loop without a bound burns balance on a
   page that will never accept the answer.

## Flow B: a reCAPTCHA v2 token

The token has to reach the widget, so this part is JavaScript in the
page and it is the part to test on your own page first:

1. **Execute Python code** → `solve_recaptcha_v2({sitekey}, {pageurl})`
   → `{token}`.
2. **Run JavaScript function on web page**:

   ```javascript
   function (token) {
     var box = document.getElementById('g-recaptcha-response');
     if (!box) { return 'no g-recaptcha-response field'; }
     box.value = token;
     box.dispatchEvent(new Event('input', {bubbles: true}));
     box.dispatchEvent(new Event('change', {bubbles: true}));
     return 'ok';
   }
   ```

   with `{token}` as the argument.

3. Submit the form and check the result.

This writes the token into the field the form submits. It does not fire
the widget's own callback, so a page that validates through the callback
needs a different approach. `sitekey` and `pageurl` must be the ones of
the page the flow is on: the service answers a token for the pair it is
given, and the site rejects it for any other.

reCAPTCHA v3 is the same with `solve_recaptcha_v3`, passing the `action`
and the `min_score` the site expects.

Turnstile is `solve_turnstile`. Its token is only valid from the exit IP
that solved it, which is fine here: Octoparse AI runs on this machine and
the request the token is pasted into leaves from the same machine.

## Alternative: Send HTTP Request

For the token types no Python is needed. The two calls are the ones the
official client makes.

**Upload** — Method `POST`, URL `https://api.dbcapi.me/api/captcha`,
body as form fields:

| Field | Value |
| --- | --- |
| `username` / `password`, or `authtoken` | the account |
| `type` | `4` for reCAPTCHA v2, `5` for v3, `12` for Turnstile |
| `token_params` | JSON string: `{"googlekey": "...", "pageurl": "..."}` (`turnstile_params` for type 12) |

Store the response into `{uploaded}`; the id of the solution is
`{uploaded.captcha}`. The service may answer `303` with the id in the
`Location` header instead of a body: if the command stops at the
redirect, take the id from there, or use the Python block.

**Poll** — Method `GET`, URL
`https://api.dbcapi.me/api/captcha/{uploaded.captcha}`, store into
`{solution}`. While `{solution.text}` is empty the CAPTCHA is still
being solved; a `Wait` between attempts of a few seconds is enough.
`{solution.is_correct}` tells whether the answer was accepted.

For an image the upload has to carry the file, and this command only
sends a text body: use `solve_image` instead, which takes the path of
the screenshot directly.

## When DeathByCaptcha is the answer

Octoparse AI already solves image CAPTCHAs on its own, at $0.0015 per
execution from its platform credits, and so does the `Solve CAPTCHA` step
of the visual scraper at $1 per thousand attempts. Use this guide when:

- the challenge is not one its commands cover: reCAPTCHA, Turnstile and
  the token types are not in that list;
- one balance serves every tool of the stack instead of one credit pool
  per product;
- the same solve has to be reproducible outside the tool, in a service
  or a test.

It is not a way around a site's rules: use it only on pages you are
allowed to automate, and see `RESPONSIBLE_USE.md`.

## Tests

```bash
python -m pytest tests/test_octoparse_block.py -v          # no network
python -m pytest tests/test_octoparse_integration.py -v    # live, costs balance
```

The integration test runs the same functions the block runs, on a sample
image of this repository and on Google's reCAPTCHA demo page, and skips
itself when the credentials are not in the environment.
