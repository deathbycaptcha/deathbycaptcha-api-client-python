# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Changed
- The Selenium sample now uses `HttpClient` (HTTPS) instead of the
  socket client, keeps verbose mode off so the token never reaches a
  log, confirms the result with `WebDriverWait` instead of
  `time.sleep`, injects the token through the response field, the
  `input` and `change` events and the widget callback, supports
  `DBC_AUTHTOKEN`, and exits non-zero when the solve cannot be proven.

### Added
- Browser-Use example (`examples/browser_use/`) with the solvers, a
  registered controller action that solves reCAPTCHA v2 and writes the
  token without returning it to the model, a Playwright runner for the
  tested half, unit tests, a live test and its CI workflow.
- Robot Framework example (`examples/robotframework/`) with the keyword
  library, the demo suite, the token walk script, unit tests, a live
  test and its CI workflow.
- Crawl4AI example (`examples/crawl4ai/`) with the solvers, a crawl
  built on the navigation hooks and a CSS extraction pipeline, unit
  tests, a live test and its CI workflow.
- Crawlee example (`examples/crawlee/`) with the solvers, a crawler
  built on the navigation hooks, unit tests, a live test and its CI
  workflow.
- Scrapy downloader middleware example (`examples/scrapy/`) for
  cookie-based challenges, with a sample spider and a settings guide.
- Octoparse AI block example (`examples/octoparse/`) with the functions
  for the Execute Python code block, a guide with both flows and unit and
  live tests.

### Security
- Verbose mode is off by default and redacts `username`, `password` and
  `authtoken` when it is enabled.

### Fixed
- The Playwright reCAPTCHA v2 sample injects the token as a value instead of
  JavaScript source, calls the widget callback, and no longer prints the
  solved token.
- The Playwright samples use the HTTPS client by default.

## [4.7.1] - 2026-03-09

### Added
- Integrated Selenium reCAPTCHA v2 sample from `deathbycaptcha-python-selenium` repository
  - Located at `examples/deathbycaptcha-python-selenium/`
  - Includes improved script with browser selection (Firefox/Chrome) and headless mode support
  - Dedicated README with setup and usage instructions
- GitHub Actions workflow for Selenium sample validation (`.github/workflows/selenium-sample.yml`)
  - Validates syntax and imports on every push/PR
  - Runs live Selenium test when DBC secrets are configured
  - Uploads debug artifacts (screenshots, logs)
- GitHub Actions workflow for automatic PyPI publishing (`.github/workflows/publish.yml`)
  - Triggers on GitHub releases
  - Verifies version tag matches `pyproject.toml`
  - Publishes package to PyPI using API token
- Table of contents (index) in main README for easier navigation
- Featured section in README highlighting Selenium sample with quick start instructions
- Documentation for `PYPI_API_TOKEN` secret in `CREDENTIALS.md`

### Changed
- README badges section now includes:
  - Selenium Sample workflow status
  - Publish to PyPI workflow status
- Selenium sample script enhanced with:
  - Automatic fallback to import from `src/` if package not installed
  - Environment variable support for `BROWSER` and `HEADLESS` mode
  - Improved error handling and missing import fixes

## [4.7.0] - 2026-02-11

### Added
- Support for Python 3.13
- Support for Python 3.14
- Support for Python 3.15
- `.env.sample` template for integration-test credentials
- Local helper script `run-gitlab-ci-local.sh` for running GitLab CI jobs with credentials from `.env`
- Agent and CI documentation for credentials setup:
	- `CREDENTIALS.md`
	- `.github/ACTIONS.md`
	- `.gitlab/README.md`
	- `.github/COVERAGE-GUIDE.md`
- Python 3.14 specialized image CAPTCHA integration test (`type=0`) with polling flow validation
- Repository-hosted coverage badge SVG at `.github/badges/coverage.svg`

### Changed
- Integration tests now load credentials from environment variables (`DBC_TEST_USERNAME` / `DBC_TEST_PASSWORD`) instead of hardcoded values
- GitHub Actions test workflow updated to:
	- consume repository secrets (`DBC_USERNAME` / `DBC_PASSWORD`)
	- run Python 3.14 image CAPTCHA integration coverage job
	- generate and publish coverage badge without external services
- GitLab CI updated to map CI variables into test variables for credential-based integration tests
- Test documentation updated to reflect env-based credentials and CI behavior
