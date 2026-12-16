# [DeathByCaptcha](https://deathbycaptcha.com/)


<p align="center">
    <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-python#readme"><img alt="Python" src="https://img.shields.io/badge/%E2%80%BA-Python-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=555555"></a>
  <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-nodejs#readme"><img alt="Node.js" src="https://img.shields.io/badge/Node.js-339933?style=for-the-badge&logo=nodedotjs&logoColor=white"></a>
  <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-dotnet#readme"><img alt=".NET" src="https://img.shields.io/badge/.NET-512BD4?style=for-the-badge&logo=dotnet&logoColor=white"></a>
  <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-java#readme"><img alt="Java" src="https://img.shields.io/badge/Java-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white"></a>
  <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-php#readme"><img alt="PHP" src="https://img.shields.io/badge/PHP-777BB4?style=for-the-badge&logo=php&logoColor=white"></a>
  <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-perl#readme"><img alt="Perl" src="https://img.shields.io/badge/Perl-39457E?style=for-the-badge&logo=perl&logoColor=white"></a>
  <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-c11#readme"><img alt="C" src="https://img.shields.io/badge/C-A8B9CC?style=for-the-badge&logo=c&logoColor=black"></a>
  <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-cpp#readme"><img alt="C++" src="https://img.shields.io/badge/C%2B%2B-00599C?style=for-the-badge&logo=cplusplus&logoColor=white"></a>
  <a href="https://github.com/deathbycaptcha/deathbycaptcha-api-client-go#readme"><img alt="Go" src="https://img.shields.io/badge/Go-00ADD8?style=for-the-badge&logo=go&logoColor=white"></a>
</p>


## 📖 Introduction

The [DeathByCaptcha](https://deathbycaptcha.com) Python client is the official library for the DeathByCaptcha **captcha solving service**. It provides a simple, well-documented interface for integrating CAPTCHA solving into automation workflows — a particularly common need when you use it as a **captcha solver for web scraping**, where CAPTCHAs block access to the pages you need to extract data from. It supports both the HTTPS API (encrypted transport — recommended when security is a priority) and the socket-based API (faster and lower latency, recommended for high-throughput production workloads).

Key features:

- 🧩 Send image, audio and modern token-based CAPTCHA types (reCAPTCHA v2/v3, Turnstile, GeeTest, etc.).
- 🔄 Unified client API across HTTP and socket transports — switching implementations is straightforward.
- 🔐 Built-in support for proxies, timeouts and advanced token parameters for modern CAPTCHA flows.

Quick start example (HTTP):

```python
import deathbycaptcha

client = deathbycaptcha.HttpClient("your_username", "your_password")
captcha = client.decode("path/to/captcha.jpg", timeout=120)
if captcha:
    print(captcha["text"])
```

> **🚌 Transport options:** Use `HttpClient` for encrypted HTTPS communication — credentials and data travel over TLS. Use `SocketClient` for lower latency and higher throughput — it is faster but communicates over a plain TCP connection to `api.dbcapi.me` on ports `8123–8130`.

---

### Tests Status

[![Tests](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/actions/workflows/tests.yml/badge.svg)](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/actions/workflows/tests.yml)
[![Coverage](https://raw.githubusercontent.com/deathbycaptcha/deathbycaptcha-api-client-python/master/.github/badges/coverage.svg)](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/actions/workflows/tests.yml)

---

## 🗂️ Index

- [Installation](#installation)
    - [From PyPI (Recommended)](#from-pypi-recommended)
    - [From GitHub Repository](#from-github-repository)
- [How to Use DBC API Clients](#how-to-use-dbc-api-clients)
    - [Common Clients' Interface](#common-clients-interface)
    - [Available Methods](#captcha-methods)
- [Credentials & Configuration](#credentials--configuration)
    - [Quick Setup](#quick-setup)
- [CAPTCHA Types Quick Reference & Examples](#captcha-types-reference)
    - [Quick Start](#quick-start)
    - [Type Reference](#sample-index-by-captcha-type)
    - [Per-Type Code Snippets](#quick-type-snippets)
- [CAPTCHA Types Extended Reference](#captcha-types-extended-reference)
    - [reCAPTCHA Image-Based API — Deprecated (Types 2 & 3)](#recaptcha-image-based-api)
    - [reCAPTCHA Token API (v2 & v3)](#recaptcha-token-api)
    - [reCAPTCHA v2 API FAQ](#recaptcha-v2-api-faq)
    - [What is reCAPTCHA v3?](#what-is-recaptcha-v3)
    - [reCAPTCHA v3 API FAQ](#recaptcha-v3-api-faq)
    - [Amazon WAF API (Type 16)](#amazon-waf-api-faq)
    - [Cloudflare Turnstile API (Type 12)](#cloudflare-turnstile-api-faq)
    - [Featured Sample: Selenium reCAPTCHA v2](#-featured-sample-selenium-recaptcha-v2)
    - [Featured Sample: Playwright reCAPTCHA v2](#-featured-sample-playwright-recaptcha-v2)
    - [Example: Scrapy downloader middleware](#-example-scrapy-downloader-middleware)
    - [Example: Octoparse AI block](#-example-octoparse-ai-block)
    - [Example: Crawlee crawler](#-example-crawlee-crawler)
    - [Example: Crawl4AI crawl](#-example-crawl4ai-crawl)
    - [Example: Browser-Use action](#-example-browser-use-action)
    - [Example: Robot Framework keywords](#-example-robot-framework-keywords)


<a id="installation"></a>
## 🛠️ Installation

<a id="from-pypi-recommended"></a>
### 📦 From PyPI (Recommended)

```bash
pip install deathbycaptcha-official
```

<a id="from-github-repository"></a>
### 🐙 From GitHub Repository

For the latest development version or to contribute:

```bash
git clone https://github.com/deathbycaptcha/deathbycaptcha-api-client-python.git
cd deathbycaptcha-api-client-python
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing you to test changes locally.

<a id="how-to-use-dbc-api-clients"></a>
## 🚀 How to Use DBC API Clients

<a id="common-clients-interface"></a>
### 🔌 Common Clients' Interface

All clients must be instantiated with your DeathByCaptcha credentials — either *username* and *password*, or an *authtoken* (available in the DBC user panel). Replace `HttpClient` with `SocketClient` to use the socket transport instead.

```python
import deathbycaptcha

# Username + password (HTTPS transport — encrypted, recommended when security matters)
client = deathbycaptcha.HttpClient(username, password)

# Username + password (socket transport — faster, lower latency, recommended for high throughput)
# client = deathbycaptcha.SocketClient(username, password)

# Authtoken — Option A: alongside username/password
client = deathbycaptcha.HttpClient(username, password, authtoken)

# Authtoken — Option B: token only (pass None for username and password)
# client = deathbycaptcha.HttpClient(None, None, authtoken)
```

| Transport | Class | Best for |
|---|---|---|
| HTTPS | `deathbycaptcha.HttpClient` | Encrypted TLS transport — safer for credential handling and network-sensitive environments |
| Socket | `deathbycaptcha.SocketClient` | Plain TCP — faster and lower latency, recommended for high-throughput production workloads |

All clients share the same interface. Below is a summary of every available method and its pseudo-code signature.

<a id="captcha-methods"></a>

| Method | Signature | Returns | Description |
|---|---|---|---|
| `upload()` | `upload(captcha=None, **kwargs)` | `dict` or `None` | Upload a CAPTCHA for solving without waiting. `captcha` is a file path or file-like object; `kwargs` carry type-specific params (`token_params`, `waf_params`, etc.). |
| `decode()` | `decode(captcha=None, timeout=None, **kwargs)` | `dict` or `None` | Upload and poll until solved or timed out. Preferred method for most integrations. |
| `get_captcha()` | `get_captcha(captchaId: int)` | `dict` or `None` | Fetch status and result of a previously uploaded CAPTCHA by its numeric ID. |
| `get_text()` | `get_text(captchaId: int)` | `str` or `None` | Convenience wrapper — return only the `text` value from `get_captcha()`. |
| `report()` | `report(captchaId: int)` | `bool` | Report a CAPTCHA as incorrectly solved to request a refund. Only report genuine errors. |
| `get_balance()` | `get_balance()` | `float` | Return the current account balance in US cents. |

### 📬 CAPTCHA Result Object

All methods that return a solved CAPTCHA return a plain `dict` with the following keys:

| Key | Type | Description |
|---|---|---|
| `"captcha"` | `int` | Numeric CAPTCHA ID assigned by DBC |
| `"text"` | `str` | Solved text or token (the value you inject into the page) |
| `"is_correct"` | `bool` | Whether DBC considers the solution correct |

```python
# Example result dict
{
    "captcha": 123456789,
    "text": "03AOPBWq_...",
    "is_correct": True
}
```

### 💡 Full Usage Example

```python
import deathbycaptcha

client = deathbycaptcha.HttpClient(username, password)

try:
    print("Balance:", client.get_balance(), "US cents")

    captcha = client.decode("path/to/captcha.jpg", timeout=120)
    if captcha:
        print("Solved CAPTCHA %d: %s" % (captcha["captcha"], captcha["text"]))

        # Report only if you are certain the solution is wrong:
        # client.report(captcha["captcha"])

except deathbycaptcha.AccessDeniedException:
    print("Access denied — check your credentials and/or balance")
```

<a id="credentials--configuration"></a>
## 🔑 Credentials & Configuration

For detailed information about setting up credentials for different environments, see [CREDENTIALS.md](CREDENTIALS.md):

- **Local Development**: Use `.env` file with `pytest`
- **gitlab-ci-local**: Test CI pipeline locally with `./run-gitlab-ci-local.sh`
- **GitHub Actions**: Configure repository secrets
- **GitLab CI**: Configure project CI/CD variables

<a id="quick-setup"></a>
### ⚡ Quick Setup

```bash
# ① Copy template and add credentials
cp .env.sample .env
# Edit .env with your username and password

# ② Run tests locally (fastest)
python -m pytest tests/ -v

# ③ Test GitLab CI pipeline locally before pushing
./run-gitlab-ci-local.sh

# ④ Push to repo for GitHub Actions and GitLab CI
git push
```

See [CREDENTIALS.md](CREDENTIALS.md) for complete setup instructions for each environment.

<a id="captcha-types-reference"></a>
## 🧩 CAPTCHA Types Quick Reference & Examples

This section covers every supported CAPTCHA type, how to run the corresponding example scripts, and ready-to-copy code snippets. Start with the Quick Start below, then use the Type Reference to find the type you need.

<a id="quick-start"></a>
### 🏁 Quick Start

1. **📦 Install the library** (see [Installation](#installation))
2. **📂 Navigate to the `examples/` directory** and run the script for the type you need:

```bash
cd examples
python example.Normal_Captcha.py

# Balance check (accepts credentials as arguments):
python get_balance.py <username> <password> <HTTP|socket>
```

> ⚠️ Always run examples from the `examples/` directory so the `images/` folder is accessible to scripts that need it.

Before running any script, add your DBC credentials inside it:

```python
username = "your_username"
password = "your_password"
```

<a id="sample-index-by-captcha-type"></a>
### 📋 Type Reference

The table below maps every supported type to its use case, a code snippet, and the corresponding example file in `examples/`.

| Type ID | CAPTCHA Type | Use Case | Quick Use | Python Sample |
| --- | --- | --- | --- | --- |
| 0 | Standard Image | Basic image CAPTCHA | [snippet](#sample-type-0-standard-image) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Normal_Captcha.py) |
| 2 | ~~reCAPTCHA Coordinates~~ | Deprecated — do not use for new integrations | — | — |
| 3 | ~~reCAPTCHA Image Group~~ | Deprecated — do not use for new integrations | — | — |
| 4 | reCAPTCHA v2 Token | reCAPTCHA v2 token solving | [snippet](#sample-type-4-recaptcha-v2-token) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.reCAPTCHA_v2.py) |
| 5 | reCAPTCHA v3 Token | reCAPTCHA v3 with risk scoring | [snippet](#sample-type-5-recaptcha-v3-token) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.reCAPTCHA_v3.py) |
| 25 | reCAPTCHA v2 Enterprise | reCAPTCHA v2 Enterprise tokens | [snippet](#sample-type-25-recaptcha-v2-enterprise) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.reCAPTCHA_v2_enterprise.py) |
| 8 | GeeTest v3 | Geetest v3 verification | [snippet](#sample-type-8-geetest-v3) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Geetest_v3.py) |
| 9 | GeeTest v4 | Geetest v4 verification | [snippet](#sample-type-9-geetest-v4) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Geetest_v4.py) |
| 11 | Text CAPTCHA | Text-based question solving | [snippet](#sample-type-11-text-captcha) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Textcaptcha.py) |
| 12 | Cloudflare Turnstile | Cloudflare Turnstile token | [snippet](#sample-type-12-cloudflare-turnstile) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Turnstile.py) |
| 13 | Audio CAPTCHA | Audio CAPTCHA solving | [snippet](#sample-type-13-audio-captcha) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Audio.py) |
| 14 | Lemin | Lemin CAPTCHA | [snippet](#sample-type-14-lemin) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Lemin.py) |
| 15 | Capy | Capy CAPTCHA | [snippet](#sample-type-15-capy) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Capy.py) |
| 16 | Amazon WAF | Amazon WAF verification | [snippet](#sample-type-16-amazon-waf) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.AmazonWaf.py) |
| 17 | Siara | Siara CAPTCHA | [snippet](#sample-type-17-siara) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Siara.py) |
| 18 | MTCaptcha | Mtcaptcha CAPTCHA | [snippet](#sample-type-18-mtcaptcha) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Mtcaptcha.py) |
| 19 | Cutcaptcha | Cutcaptcha CAPTCHA | [snippet](#sample-type-19-cutcaptcha) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Cutcaptcha.py) |
| 20 | Friendly Captcha | Friendly Captcha | [snippet](#sample-type-20-friendly-captcha) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Friendly.py) |
| 21 | DataDome | Datadome verification | [snippet](#sample-type-21-datadome) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Datadome.py) |
| 23 | Tencent | Tencent CAPTCHA | [snippet](#sample-type-23-tencent) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Tencent.py) |
| 24 | ATB | ATB CAPTCHA | [snippet](#sample-type-24-atb) | [open](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Atb.py) |

<a id="quick-type-snippets"></a>
### 📝 Per-Type Code Snippets

Minimal usage snippet for each supported type. Use these as a starting point and refer to the full example files in `examples/` for complete implementations.

<a id="sample-type-0-standard-image"></a>
#### 🖼️ Sample Type 0: Standard Image
Official description: [Supported CAPTCHAs](https://deathbycaptcha.com/api#supported_captchas)
Full sample: [example.Normal_Captcha.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Normal_Captcha.py)

```python
captcha = client.decode("images/normal.jpg", timeout=120)
```

---

<a id="sample-type-4-recaptcha-v2-token"></a>
#### 🤖 Sample Type 4: reCAPTCHA v2 Token
Official description: [reCAPTCHA Token API (v2)](https://deathbycaptcha.com/api/newtokenrecaptcha#token-v2)
Full sample: [example.reCAPTCHA_v2.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.reCAPTCHA_v2.py)

```python
import json

token_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "googlekey": "sitekey",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=4, token_params=token_params)
```

---

<a id="sample-type-5-recaptcha-v3-token"></a>
#### 🤖 Sample Type 5: reCAPTCHA v3 Token
Official description: [reCAPTCHA v3](https://deathbycaptcha.com/api/newtokenrecaptcha#reCAPTCHAv3)
Full sample: [example.reCAPTCHA_v3.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.reCAPTCHA_v3.py)

```python
import json

token_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "googlekey": "sitekey",
        "pageurl": "https://target",
        "action": "verify",
        "min_score": 0.3,
    }
)
captcha = client.decode(type=5, token_params=token_params)
```

---

<a id="sample-type-25-recaptcha-v2-enterprise"></a>
#### 🏢 Sample Type 25: reCAPTCHA v2 Enterprise
Official description: [reCAPTCHA v2 Enterprise](https://deathbycaptcha.com/api/newtokenrecaptcha#reCAPTCHAv2Enterprise)
Full sample: [example.reCAPTCHA_v2_enterprise.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.reCAPTCHA_v2_enterprise.py)

```python
import json

token_enterprise_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "googlekey": "sitekey",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=25, token_enterprise_params=token_enterprise_params)
```

---

<a id="sample-type-8-geetest-v3"></a>
#### 🧩 Sample Type 8: GeeTest v3
Official description: [GeeTest](https://deathbycaptcha.com/api/geetest)
Full sample: [example.Geetest_v3.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Geetest_v3.py)

```python
import json

geetest_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "gt": "gt_value",
        "challenge": "challenge_value",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=8, geetest_params=geetest_params)
```

---

<a id="sample-type-9-geetest-v4"></a>
#### 🧩 Sample Type 9: GeeTest v4
Official description: [GeeTest](https://deathbycaptcha.com/api/geetest)
Full sample: [example.Geetest_v4.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Geetest_v4.py)

```python
import json

geetest_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "captcha_id": "captcha_id",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=9, geetest_params=geetest_params)
```

---

<a id="sample-type-11-text-captcha"></a>
#### 💬 Sample Type 11: Text CAPTCHA
Official description: [Text CAPTCHA](https://deathbycaptcha.com/api/textcaptcha)
Full sample: [example.Textcaptcha.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Textcaptcha.py)

```python
captcha = client.decode(type=11, textcaptcha="What is two plus two?")
```

---

<a id="sample-type-12-cloudflare-turnstile"></a>
#### ☁️ Sample Type 12: Cloudflare Turnstile
Official description: [Cloudflare Turnstile](https://deathbycaptcha.com/api/turnstile)
Full sample: [example.Turnstile.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Turnstile.py)

```python
import json

turnstile_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "sitekey": "sitekey",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=12, turnstile_params=turnstile_params)
```

---

<a id="sample-type-13-audio-captcha"></a>
#### 🔊 Sample Type 13: Audio CAPTCHA
Official description: [Audio CAPTCHA](https://deathbycaptcha.com/api/audio)
Full sample: [example.Audio.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Audio.py)

```python
import base64

with open("images/audio.mp3", "rb") as f:
    audio_b64 = base64.b64encode(f.read()).decode()
captcha = client.decode(type=13, audio=audio_b64, language="en")
```

---

<a id="sample-type-14-lemin"></a>
#### 🔵 Sample Type 14: Lemin
Official description: [Lemin](https://deathbycaptcha.com/api/lemin)
Full sample: [example.Lemin.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Lemin.py)

```python
import json

lemin_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "captchaid": "CROPPED_xxx",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=14, lemin_params=lemin_params)
```

---

<a id="sample-type-15-capy"></a>
#### 🏴 Sample Type 15: Capy
Official description: [Capy](https://deathbycaptcha.com/api/capy)
Full sample: [example.Capy.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Capy.py)

```python
import json

capy_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "captchakey": "PUZZLE_xxx",
        "api_server": "https://api.capy.me/",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=15, capy_params=capy_params)
```

---

<a id="sample-type-16-amazon-waf"></a>
#### 🛡️ Sample Type 16: Amazon WAF
Official description: [Amazon WAF](https://deathbycaptcha.com/api/amazonwaf)
Full sample: [example.AmazonWaf.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.AmazonWaf.py)

```python
import json

waf_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "sitekey": "sitekey",
        "pageurl": "https://target",
        "iv": "iv_value",
        "context": "context_value",
    }
)
captcha = client.decode(type=16, waf_params=waf_params)
```

---

<a id="sample-type-17-siara"></a>
#### 🔍 Sample Type 17: Siara
Official description: [Siara](https://deathbycaptcha.com/api/siara)
Full sample: [example.Siara.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Siara.py)

```python
import json

siara_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "slideurlid": "slide_master_url_id",
        "pageurl": "https://target",
        "useragent": "Mozilla/5.0",
    }
)
captcha = client.decode(type=17, siara_params=siara_params)
```

---

<a id="sample-type-18-mtcaptcha"></a>
#### 🔒 Sample Type 18: MTCaptcha
Official description: [MTCaptcha](https://deathbycaptcha.com/api/mtcaptcha)
Full sample: [example.Mtcaptcha.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Mtcaptcha.py)

```python
import json

mtcaptcha_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "sitekey": "MTPublic-xxx",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=18, mtcaptcha_params=mtcaptcha_params)
```

---

<a id="sample-type-19-cutcaptcha"></a>
#### ✂️ Sample Type 19: Cutcaptcha
Official description: [Cutcaptcha](https://deathbycaptcha.com/api/cutcaptcha)
Full sample: [example.Cutcaptcha.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Cutcaptcha.py)

```python
import json

cutcaptcha_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "apikey": "api_key",
        "miserykey": "misery_key",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=19, cutcaptcha_params=cutcaptcha_params)
```

---

<a id="sample-type-20-friendly-captcha"></a>
#### 💚 Sample Type 20: Friendly Captcha
Official description: [Friendly Captcha](https://deathbycaptcha.com/api/friendly)
Full sample: [example.Friendly.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Friendly.py)

```python
import json

friendly_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "sitekey": "FCMG...",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=20, friendly_params=friendly_params)
```

---

<a id="sample-type-21-datadome"></a>
#### 🛡️ Sample Type 21: DataDome
Official description: [DataDome](https://deathbycaptcha.com/api/datadome)
Full sample: [example.Datadome.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Datadome.py)

```python
import json

datadome_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "pageurl": "https://target",
        "captcha_url": "https://target/captcha",
    }
)
captcha = client.decode(type=21, datadome_params=datadome_params)
```

---

<a id="sample-type-23-tencent"></a>
#### 🇨🇳 Sample Type 23: Tencent
Official description: [Tencent](https://deathbycaptcha.com/api/tencent)
Full sample: [example.Tencent.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Tencent.py)

```python
import json

tencent_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "appid": "appid",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=23, tencent_params=tencent_params)
```

---

<a id="sample-type-24-atb"></a>
#### 🏷️ Sample Type 24: ATB
Official description: [ATB](https://deathbycaptcha.com/api/atb)
Full sample: [example.Atb.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Atb.py)

```python
import json

atb_params = json.dumps(
    {
        "proxy": "http://user:pass@127.0.0.1:1234",
        "proxytype": "HTTP",
        "appid": "appid",
        "apiserver": "https://cap.aisecurius.com",
        "pageurl": "https://target",
    }
)
captcha = client.decode(type=24, atb_params=atb_params)
```

<a id="captcha-types-extended-reference"></a>
## 📚 CAPTCHA Types Extended Reference

Full API-level documentation for selected CAPTCHA types: parameter references, payload schemas, request/response formats, token lifespans, and integration notes.

<a id="-featured-sample-selenium-recaptcha-v2"></a>
### ⭐ Featured Sample: Selenium reCAPTCHA v2

This repository includes an integrated Selenium sample at:

- `examples/deathbycaptcha-python-selenium/`

Use this sample when you need a browser-automation flow that extracts `sitekey`, requests a token using DeathByCaptcha (`type=4`), injects it into the page, and submits the form.

Quick run:

```bash
pip install -e .
pip install -r examples/deathbycaptcha-python-selenium/requirements.txt
cp examples/deathbycaptcha-python-selenium/.env.example examples/deathbycaptcha-python-selenium/.env

# edit .env with DBC_USERNAME and DBC_PASSWORD
cd examples/deathbycaptcha-python-selenium
python python_selenium_example.py
```

See detailed usage in [examples/deathbycaptcha-python-selenium/README.md](examples/deathbycaptcha-python-selenium/README.md).

---

<a id="-featured-sample-playwright-recaptcha-v2"></a>
### ⭐ Featured Sample: Playwright reCAPTCHA v2

This repository includes an integrated Playwright sample at:

- `examples/deathbycaptcha-python-playwright/`

Use this sample when you need a browser-automation flow that extracts `sitekey`, requests a token using DeathByCaptcha (`type=4`), injects it into the page, and submits the form — using Playwright instead of Selenium.

Included examples:
- `python_playwright_example.py` — reCAPTCHA v2
- `python_playwright_amazon_waf_example.py` — Amazon WAF

Quick run:

```bash
pip install -e .
pip install -r examples/deathbycaptcha-python-playwright/requirements.txt
playwright install
cp examples/deathbycaptcha-python-playwright/.env.example examples/deathbycaptcha-python-playwright/.env

# edit .env with DBC_USERNAME and DBC_PASSWORD
cd examples/deathbycaptcha-python-playwright
python python_playwright_example.py
```

See detailed usage in [examples/deathbycaptcha-python-playwright/README.md](examples/deathbycaptcha-python-playwright/README.md).

---

<a id="-example-scrapy-downloader-middleware"></a>
### 🕷️ Example: Scrapy downloader middleware

`examples/scrapy/` contains a downloader middleware that intercepts a
cookie-based challenge, solves it with DeathByCaptcha and retries the request.

- Works without a browser: Amazon WAF and DataDome cookie challenges.
- Does not work without a browser: reCAPTCHA and GeeTest. Scrapy does not
  execute JavaScript, so the middleware raises `EscalationRequired` and
  points to the Playwright samples.
- The token is never logged.

Quick start:

```bash
pip install -e .
pip install -r examples/scrapy/requirements.txt
scrapy runspider examples/scrapy/spider.py
```

See settings, proxy requirements and limitations in
[examples/scrapy/README.md](examples/scrapy/README.md).

---

<a id="-example-octoparse-ai-block"></a>
### 🤖 Example: Octoparse AI block

`examples/octoparse/` contains the functions for the **Execute Python
code** block of Octoparse AI (the Windows RPA tool), so a visual flow can
ask for a CAPTCHA solution and write the answer into the page.

- Covers image CAPTCHAs (type 0) and the token types a page accepts:
  reCAPTCHA v2 and v3, Turnstile.
- Reads `DBC_AUTHTOKEN` or `DBC_USERNAME`/`DBC_PASSWORD` from the
  environment of the machine that runs Octoparse, never from the flow.
- Verbose stays off, so neither the account nor a token reaches the log
  of a run.
- The block runs on the local Python environment, where this package is
  installed; the README of the example has the step by step and the same
  two calls spelled out as **Send HTTP Request** commands.

```bash
pip install -e .
pip install -r examples/octoparse/requirements.txt
```

See the block setup, both flows and the limits in
[examples/octoparse/README.md](examples/octoparse/README.md).

---

<a id="-example-crawlee-crawler"></a>
### 🕸️ Example: Crawlee crawler

`examples/crawlee/` solves a CAPTCHA from a
[Crawlee](https://crawlee.dev/python) crawler through DeathByCaptcha,
from the navigation hooks: the post-navigation hook detects the widget,
buys the token and hands it to the page, and the handler reads the
result.

- Hooks: `pre_navigation_hook` blocks the static assets,
  `post_navigation_hook` runs the CAPTCHA walk, the request handler
  pushes the outcome to the dataset.
- One token per URL and `max_request_retries=1`, so a retry never pays
  for the same solve twice.
- The official client is synchronous, so the solve runs in a thread and
  the crawler keeps serving the browser.
- The sample crawler solves Google's reCAPTCHA demo, the same steps as
  the Selenium, Playwright and Scrapy examples here.

```bash
pip install -e .
pip install -r examples/crawlee/requirements.txt
python examples/crawlee/crawler.py
```

See the setup, the hooks and the limits in
[examples/crawlee/README.md](examples/crawlee/README.md).

---

<a id="-example-crawl4ai-crawl"></a>
### 🤖 Example: Crawl4AI crawl

`examples/crawl4ai/` solves a CAPTCHA from a
[Crawl4AI](https://docs.crawl4ai.com) crawl through DeathByCaptcha,
from the navigation hooks: `after_goto` detects the widget, buys the
token and hands it to the page, and a CSS extraction strategy turns the
result into structured data.

- Hooks: `on_page_context_created` blocks the static assets,
  `after_goto` runs the CAPTCHA walk and waits for the success state.
- One token per URL, so a retried run never pays for the same solve
  twice.
- The official client is synchronous, so the solve runs in a thread and
  the crawler keeps serving the browser.
- The tiny success page of the demo trips Crawl4AI's anti-bot check;
  the example returns the page the crawl produced through
  `fallback_fetch_function`, the rescue its own documentation marks.

```bash
pip install -e .
pip install -r examples/crawl4ai/requirements.txt
python examples/crawl4ai/crawler.py
```

See the setup, the hooks and the limits in
[examples/crawl4ai/README.md](examples/crawl4ai/README.md).

---

<a id="-example-browser-use-action"></a>
### 🤖 Example: Browser-Use action

`examples/browser_use/` registers a **Browser-Use controller action**
that solves reCAPTCHA v2 with DeathByCaptcha and writes the token into
the form in the same call, so the agent moves on instead of looping on
the challenge.

- `solver.py`: the framework-free half — read `data-sitekey`, solve type
  4, write `#g-recaptcha-response`, fire the events and the widget
  callback, submit and check the page.
- `action.py`: the registered action; it receives the browser session
  browser-use injects, returns a sentence and never the token (every
  action result stays in the model's conversation).
- `run.py`: the tested half with Playwright, no model and no key;
  `tests/test_browser_use_integration.py` runs it live against Google's
  own demo in CI.
- Pinned to `browser-use>=0.13,<1`: version 1.0 removed the session
  injection, and the README explains the difference.

```bash
pip install -e .
pip install -r examples/browser_use/requirements.txt
python -m playwright install chromium
python examples/browser_use/run.py
```

See the agent block, the 1.0 note and the limits in
[examples/browser_use/README.md](examples/browser_use/README.md).

---

<a id="-example-robot-framework-keywords"></a>
### 🤖 Example: Robot Framework keywords

`examples/robotframework/` turns the official client into a **Robot
Framework library**: the public methods of `DeathByCaptcha.py` become
keywords (`Solve Recaptcha V2`, `Solve Image`, `Get Balance`) without a
single Robot import in the file, so the module is testable without
Robot installed.

- The demo suite solves an image with no browser and walks the
  reCAPTCHA demo with SeleniumLibrary: launch, detect, solve, inject,
  submit.
- The suite runs at `Set Log Level    WARN` on purpose: SeleniumLibrary
  logs the JavaScript arguments at INFO and the argument is the token.
- The token walk lives in `inject.js`, the same script as the other
  examples of this family.

```bash
pip install -e .
pip install -r examples/robotframework/requirements.txt
robot examples/robotframework/demo.robot
```

See the keywords, the setup and the limits in
[examples/robotframework/README.md](examples/robotframework/README.md).

---

<a id="recaptcha-image-based-api"></a>
### ⛔ reCAPTCHA Image-Based API — Deprecated (Types 2 & 3)

> ⚠️ **Deprecated.** Types 2 (Coordinates) and 3 (Image Group) are legacy image-based reCAPTCHA challenge methods that are no longer used at captcha solving. Do not use them for new integrations — use the [reCAPTCHA Token API (v2 & v3)](#recaptcha-token-api) instead.

---

<a id="recaptcha-token-api"></a>
### 🔐 reCAPTCHA Token API (v2 & v3)

The Token-based API solves reCAPTCHA challenges by returning a token you inject directly into the page form, rather than clicking images. Given a site URL and site key, DBC solves the challenge on its side and returns a token valid for one submission.

- **Token Image API**: Provided a site URL and site key, the API returns a token that you use to submit the form on the page with the reCAPTCHA challenge.

---

<a id="recaptcha-v2-api-faq"></a>
### ❓ reCAPTCHA v2 API FAQ

**What's the Token Image API URL?**
To use the Token Image API you will have to send a HTTP POST Request to <http://api.dbcapi.me/api/captcha>
**What are the POST parameters for the Token image API?**
-   **`username`**: Your DBC account username
-   **`password`**: Your DBC account password
-   **`type`=4**: Type 4 specifies this is the reCAPTCHA v2 Token API
-   **`token_params`=json(payload)**: the data to access the recaptcha challenge
json payload structure:
    -   **`proxy`**: your proxy url and credentials (if any). Examples:
        -   <http://127.0.0.1:3128>
        -   <http://user:password@127.0.0.1:3128>

    -   **`proxytype`**: your proxy connection protocol. For supported proxy types refer to Which proxy types are supported?. Example:
        -   HTTP

    -   **`googlekey`**: the google recaptcha site key of the website with the recaptcha. For more details about the site key refer to What is a recaptcha site key?. Example:
        -   6Le-wvkSAAAAAPBMRTvw0Q4Muexq9bi0DJwx_mJ-

    -   **`pageurl`**: the url of the page with the recaptcha challenges. This url has to include the path in which the recaptcha is loaded. Example: if the recaptcha you want to solve is in <http://test.com/path1>, pageurl has to be <http://test.com/path1> and not <http://test.com>.
    -   **`data-s`**: This parameter is only required for solve the google search tokens, the ones visible, while google search trigger the robot protection. Use the data-s value inside the google search response html. For regulars tokens don't use this parameter.

The **`proxy`** parameter is optional, but we strongly recommend to use one to prevent token rejection by the provided page due to inconsistencies between the IP that solved the captcha (ours if no proxy is provided) and the IP that submitted the token for verification (yours).
**Note**: If **`proxy`** is provided, **`proxytype`** is a required parameter.
Full example of **`token_params`**:
```json
{
  "proxy": "http://127.0.0.1:3128",
  "proxytype": "HTTP",
  "googlekey": "6Le-wvkSAAAAAPBMRTvw0Q4Muexq9bi0DJwx_mJ-",
  "pageurl": "http://test.com/path_with_recaptcha"
}
```
Example of **`token_params`** for google search captchas:
```json
{
  "googlekey": "6Le-wvkSA...",
  "pageurl": "...",
  "data-s": "IUdfh4rh0sd..."
}
```
**What's the response from the Token image API?**
The token image API response has the same structure as regular captchas' response. Refer to Polling for uploaded CAPTCHA status for details about the response. The token will come in the text key of the response. It's valid for one use and has a 2 minute lifespan. It will be a string like the following:
```bash
"03AOPBWq_RPO2vLzyk0h8gH0cA2X4v3tpYCPZR6Y4yxKy1s3Eo7CHZRQntxrdsaD2H0e6S3547xi1FlqJB4rob46J0-wfZMj6YpyVa0WGCfpWzBWcLn7tO_EYsvEC_3kfLNINWa5LnKrnJTDXTOz-JuCKvEXx0EQqzb0OU4z2np4uyu79lc_NdvL0IRFc3Cslu6UFV04CIfqXJBWCE5MY0Ag918r14b43ZdpwHSaVVrUqzCQMCybcGq0yxLQf9eSexFiAWmcWLI5nVNA81meTXhQlyCn5bbbI2IMSEErDqceZjf1mX3M67BhIb4"
```

---

<a id="what-is-recaptcha-v3"></a>
### 🔎 What is reCAPTCHA v3?
This API extends the reCAPTCHA v2 Token API with two additional parameters: `action` and **minimal score (`min_score`)**.
reCAPTCHA v3 returns a score from each user, that evaluate if user is a bot or human. Then the website uses the score value that could range from 0 to 1 to decide if will accept or not the requests. Lower scores near to 0 are identified as bot.
The `action` parameter at reCAPTCHA v3 is an additional data used to separate different captcha validations like for example **login**, **register**, **sales**, **etc**.

---

<a id="recaptcha-v3-api-faq"></a>
### ❓ reCAPTCHA v3 API FAQ

**What is `action` in reCAPTCHA v3?**
Is a new parameter that allows processing user actions on the website differently.
To find this we need to inspect the javascript code of the website looking for call of grecaptcha.execute function. Example:
```javascript
grecaptcha.execute('6Lc2fhwTAAAAAGatXTzFYfvlQMI2T7B6ji8UVV_f', {action: something})
```
Sometimes it's really hard to find it and we need to look through all javascript files. We may also try to find the value of action parameter inside ___grecaptcha_cfg configuration object. Also we can call grecaptcha.execute and inspect javascript code. The API will use "verify" default value it if we won't provide action in our request.
**What is `min-score` in reCAPTCHA v3 API?**
The minimal score needed for the captcha resolution. We recommend using the 0.3 min-score value, scores highers than 0.3 are hard to get.
**What are the POST parameters for the reCAPTCHA v3 API?**
-   **`username`**: Your DBC account username
-   **`password`**: Your DBC account password
-   **`type`=5**: Type 5 specifies this is reCAPTCHA v3 API
-   **`token_params`**=json(payload): the data to access the recaptcha challenge
json payload structure:
    -   **`proxy`**: your proxy url and credentials (if any).Examples:
        -   <http://127.0.0.1:3128>
        -   <http://user:password@127.0.0.1:3128>

    -   **`proxytype`**: your proxy connection protocol. For supported proxy types refer to Which proxy types are supported?. Example:
        -   HTTP

    -   **`googlekey`**: the google recaptcha site key of the website with the recaptcha. For more details about the site key refer to What is a recaptcha site key?. Example:
        -   6Le-wvkSAAAAAPBMRTvw0Q4Muexq9bi0DJwx_mJ-

    -   **`pageurl`**: the url of the page with the recaptcha challenges. This url has to include the path in which the recaptcha is loaded. Example: if the recaptcha you want to solve is in <http://test.com/path1>, pageurl has to be <http://test.com/path1> and not <http://test.com>.

    -   **`action`**: The action name.

    -   **`min_score`**: The minimal score, usually 0.3

The **`proxy`** parameter is optional, but we strongly recommend to use one to prevent rejection by the provided page due to inconsistencies between the IP that solved the captcha (ours if no proxy is provided) and the IP that submitted the solution for verification (yours).
**Note**: If **`proxy`** is provided, **`proxytype`** is a required parameter.
Full example of **`token_params`**:
```json
{
  "proxy": "http://127.0.0.1:3128",
  "proxytype": "HTTP",
  "googlekey": "6Le-wvkSAAAAAPBMRTvw0Q4Muexq9bi0DJwx_mJ-",
  "pageurl": "http://test.com/path_with_recaptcha",
  "action": "example/action",
  "min_score": 0.3
}
```
**What's the response from reCAPTCHA v3 API?**
The response has the same structure as regular captcha. Refer to [Polling for uploaded CAPTCHA status](https://deathbycaptcha.com/api#polling-captcha) for details about the response. The solution will come in the **text** key of the response. It's valid for one use and has a 1 minute lifespan.

---

<a id="amazon-waf-api-faq"></a>
### 🛡️ Amazon WAF API (Type 16)

Amazon WAF Captcha (also referred to as AWS WAF Captcha) is part of the Intelligent Threat Mitigation system within Amazon AWS. It presents image-alignment challenges that DBC solves by returning a token you set as the `aws-waf-token` cookie on the target page.

- **Official documentation:** [deathbycaptcha.com/api/amazonwaf](https://deathbycaptcha.com/api/amazonwaf)
- **Python sample:** [examples/example.AmazonWaf.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.AmazonWaf.py)

**API URL:** Send a HTTP POST request to `http://api.dbcapi.me/api/captcha`

**POST parameters:**

-   **`username`**: Your DBC account username
-   **`password`**: Your DBC account password
-   **`type`=16**: Type 16 specifies this is the Amazon WAF API
-   **`waf_params`=json(payload)**: The data needed to access the Amazon WAF challenge

`waf_params` payload fields:

| Parameter | Required | Description |
|---|---|---|
| `proxy` | Optional\* | Proxy URL with credentials. E.g. `http://user:password@127.0.0.1:3128` |
| `proxytype` | Required if proxy set | Proxy protocol. Currently only `HTTP` is supported. |
| `sitekey` | Required | Amazon WAF site key found in the page's captcha script (value of the `key` parameter) |
| `pageurl` | Required | Full URL of the page showing the Amazon WAF challenge (must include the path) |
| `iv` | Required | Value of the `iv` parameter found in the captcha script on the page |
| `context` | Required | Value of the `context` parameter found in the captcha script on the page |
| `challengejs` | Optional | URL of the `challenge.js` script referenced on the page |
| `captchajs` | Optional | URL of the `captcha.js` script referenced on the page |

> The `proxy` parameter is optional but strongly recommended — using a proxy prevents token rejection caused by IP inconsistencies between the solving machine (DBC) and the submitting machine (yours).
> **📌 Note:** If `proxy` is provided, `proxytype` is required.

Full example of `waf_params`:

```json
{
  "proxy": "http://user:password@127.0.0.1:1234",
  "proxytype": "HTTP",
  "sitekey": "AQIDAHjcYu/GjX+QlghicBgQ/7bFaQZ+m5FKCMDnO+vTbNg96AHDh0IR5vgzHNceHYqZR+GO...",
  "pageurl": "https://efw47fpad9.execute-api.us-east-1.amazonaws.com/latest",
  "iv": "CgAFRjIw2vAAABSM",
  "context": "zPT0jOl1rQlUNaldX6LUpn4D6Tl9bJ8VUQ/NrWFxPii..."
}
```

With optional `challengejs` and `captchajs`:

```json
{
  "proxy": "http://user:password@127.0.0.1:1234",
  "proxytype": "HTTP",
  "sitekey": "AQIDAHjcYu/GjX+QlghicBgQ/7bFaQZ+m5FKCMDnO+vTbNg96AHDh0IR5vgzHNceHYqZR+GO...",
  "pageurl": "https://efw47fpad9.execute-api.us-east-1.amazonaws.com/latest",
  "iv": "CgAFRjIw2vAAABSM",
  "context": "zPT0jOl1rQlUNaldX6LUpn4D6Tl9bJ8VUQ/NrWFxPii...",
  "challengejs": "https://41bcdd4fb3cb.610cd090.us-east-1.token.awswaf.com/41bcdd4fb3cb/0d21de737ccb/cd77baa6c832/challenge.js",
  "captchajs": "https://41bcdd4fb3cb.610cd090.us-east-1.captcha.awswaf.com/41bcdd4fb3cb/0d21de737ccb/cd77baa6c832/captcha.js"
}
```

**Response:** The API returns a token string valid for one use with a 1-minute lifespan. Once received, set it as the `aws-waf-token` cookie on the target page before submitting the form:

```
c3b50e60-d76c-4d13-ae25-159ec7ec3121:EQoAj4x6fnENAAAA:YIvITdQewAaLmaLXo4r6Es783keXM2ahoP...
```

---

<a id="cloudflare-turnstile-api-faq"></a>
### 🌐 Cloudflare Turnstile API (Type 12)

Cloudflare Turnstile is a CAPTCHA alternative that protects pages without requiring user interaction in most cases. DBC solves it by returning a token you inject into the target form or pass to the page's callback.

- **Official documentation:** [deathbycaptcha.com/api/turnstile](https://deathbycaptcha.com/api/turnstile)
- **Python sample:** [examples/example.Turnstile.py](https://github.com/deathbycaptcha/deathbycaptcha-api-client-python/blob/master/examples/example.Turnstile.py)

**API URL:** Send a HTTP POST request to `http://api.dbcapi.me/api/captcha`

| POST Parameter | Description |
|---|---|
| `username` | Your DBC account username |
| `password` | Your DBC account password |
| `type` | `12` — specifies this is a Turnstile API request |
| `turnstile_params` | JSON-encoded payload (see fields below) |

**`turnstile_params` payload fields:**

| Field | Required | Description |
|---|---|---|
| `proxy` | Optional | Proxy URL with optional credentials. E.g. `http://user:password@127.0.0.1:3128` |
| `proxytype` | Required if `proxy` set | Proxy connection protocol. Currently only `HTTP` is supported. |
| `sitekey` | Required | The Turnstile site key found in `data-sitekey` attribute, the captcha iframe URL, or the `turnstile.render` call. E.g. `0x4AAAAAAAGlwMzq_9z6S9Mh` |
| `pageurl` | Required | Full URL of the page hosting the Turnstile challenge, including path. E.g. `https://testsite.com/xxx-test` |
| `action` | Optional | Value of the `data-action` attribute or the `action` option passed to `turnstile.render`. |

> **📌 Note:** The `proxy` parameter is optional but strongly recommended to avoid rejection due to IP inconsistency between the solver and the submitter. If `proxy` is provided, `proxytype` becomes required.

**Example `turnstile_params` (basic):**

```json
{
    "proxy": "http://user:password@127.0.0.1:1234",
    "proxytype": "HTTP",
    "sitekey": "0x4AAAAAAAGlwMzq_9z6S9Mh",
    "pageurl": "https://testsite.com/xxx-test"
}
```

**Example `turnstile_params` with optional `action`:**

```json
{
    "proxy": "http://user:password@127.0.0.1:1234",
    "proxytype": "HTTP",
    "sitekey": "0x4AAAAAAAGlwMzq_9z6S9Mh",
    "pageurl": "https://testsite.com/xxx-test",
    "action": "login"
}
```

**Response:** The API returns a token string valid for one use with a 2-minute lifespan. Submit it via the `input[name="cf-turnstile-response"]` field (or `input[name="g-recaptcha-response"]` when reCAPTCHA compatibility mode is enabled), or pass it to the callback defined in `turnstile.render` / `data-callback`:

```
0.Ja5ditqqMhsYE6r9okpFeZVg6ixDXZcbSTzxypXJkAeN-D-VxmNaEBR_XfsPGk-nxhJFUwMERSIXk6npwAifIYfKuP5AZHeLgCAm0W6CAyJlc9WvO_t7pGYnR_wwbyUyroooPkOI9mfHeeXb1urRmsTF_kP5pU5kQ05OVx3EyuXK3nl0fd4y1u7SyYThi...
```

## ⚖️ Responsible Use

See [Responsible Use Agreement](RESPONSIBLE_USE.md).
