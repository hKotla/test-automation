# test-automation

A practice automation project covering UI tests, API tests, and CI. It is a record of what was built, how to run it, and the problems and interview topics that came up along the way.

- UI under test: [Sauce Demo](https://www.saucedemo.com/)
- API under test: [Restful Booker](https://restful-booker.herokuapp.com/)
- Stack: Python 3.12, pytest, Playwright (`pytest-playwright`), `requests`, GitHub Actions

## What the project contains

| Area | Where | What it does |
| --- | --- | --- |
| Page objects | `pages/` | One class per page: login, inventory, cart, checkout |
| UI tests | `tests/test_login.py`, `tests/test_checkout.py` | Login checks, and a checkout that buys one product |
| API tests | `tests/test_booking_api.py` | Create, read, update, and delete bookings, plus negative cases |
| Shared setup | `tests/conftest.py` | `logged_in_page` fixture |
| Test data | `test_data/login_cases.json` | Invalid login cases, kept outside the test code |
| Config | `pytest.ini` | Markers, screenshots on failure, HTML report |
| CI | `.github/workflows/tests.yml` | Runs the suite on pushes to `main` and on pull requests |

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

Credentials are not stored in the code. Set them in the terminal before running tests:

```powershell
$env:SAUCE_USERNAME = "standard_user"
$env:SAUCE_PASSWORD = "secret_sauce"
$env:BOOKER_USERNAME = "admin"
$env:BOOKER_PASSWORD = "password123"
```

These are public demo accounts. They are kept out of the code to practise the real habit: credentials come from environment variables locally, and from GitHub Secrets in CI.

For the VS Code Testing panel, put the same four names in a `.env` file in the project root. `.env` is listed in `.gitignore`, so it is not committed. The terminal does not load `.env` by default, so the `$env:` lines are still needed there.

## Running tests

```powershell
pytest
pytest -v
pytest -m smoke
pytest -m regression
pytest -m api
pytest tests/test_checkout.py -v
```

- `smoke`: quick checks of critical features. Smoke tests are also marked `regression`.
- `regression`: the full suite.
- `api`: tests that call the API directly.

The HTML report is written to `report.html`. Failure screenshots go in `test-results/`. Both are gitignored.

## What was built, in order

1. Login tests for a valid user and a wrong password ([PR #1](https://github.com/hKotla/test-automation/pull/1)).
2. An end-to-end checkout test ([PR #2](https://github.com/hKotla/test-automation/pull/2)).
3. Page Object Model, plus a GitHub Actions workflow. Branch protection requires the `ui-tests` check ([PR #3](https://github.com/hKotla/test-automation/pull/3)).
4. A `logged_in_page` fixture in `conftest.py`, so tests that need a login do not repeat it ([PR #4](https://github.com/hKotla/test-automation/pull/4)).
5. `yield` in that fixture, so setup and teardown are in one place ([PR #5](https://github.com/hKotla/test-automation/pull/5)).
6. `smoke` and `regression` markers, and `--strict-markers` ([PR #6](https://github.com/hKotla/test-automation/pull/6)).
7. Screenshots on failure ([PR #7](https://github.com/hKotla/test-automation/pull/7)).
8. An HTML report with `pytest-html` ([PR #8](https://github.com/hKotla/test-automation/pull/8)).
9. CI uploads `report.html` and `test-results/` as an artifact ([PR #9](https://github.com/hKotla/test-automation/pull/9)).
10. API tests on Restful Booker: GET, POST, auth token, PATCH, DELETE, and negative tests ([PR #10](https://github.com/hKotla/test-automation/pull/10)).
11. Fixed booking cleanup so the teardown delete actually uses the auth token ([PR #11](https://github.com/hKotla/test-automation/pull/11)).
12. Parametrized invalid logins, with the cases in a JSON file, and Sauce Demo credentials moved to environment variables and GitHub Secrets ([PR #12](https://github.com/hKotla/test-automation/pull/12)).
13. Restful Booker credentials moved the same way ([PR #13](https://github.com/hKotla/test-automation/pull/13)).
14. `add_to_cart(product_name)`, parametrized across three products ([PR #14](https://github.com/hKotla/test-automation/pull/14)).

## Problems encountered, and the usual fix

**Race condition / timing issue, together with a strict mode violation.** The checkout test passed locally and failed in CI. After the cart icon was clicked, the URL changed to `cart.html` immediately, but for a split second the old inventory page was still on screen. The locator `.inventory_item_name` matched six product names there. Playwright refuses to act when a locator matches more than one element: that is a **strict mode violation**. The fix was a more specific locator, `.cart_item .inventory_item_name`, which only matches the name inside a cart item. A race condition is when the result depends on timing. The usual fixes are a more specific locator, or Playwright's automatic waiting through `expect(...)`, rather than a fixed sleep.

**ScopeMismatch.** `logged_in_page` was given `scope="session"`, but it uses pytest-playwright's `page`, which is created fresh for each test. A fixture cannot depend on another fixture that lives for a shorter time. `logged_in_page` stays function-scoped. `auth_token` can be session-scoped because it does not depend on `page`.

**ERROR vs FAILED.** FAILED means the test ran and an assertion did not hold. ERROR means the test could not start or clean up, usually in a fixture. `ScopeMismatch` and `KeyError: 'SAUCE_USERNAME'` are errors at setup.

**PytestUnknownMarkWarning and `--strict-markers`.** A misspelled marker can silently drop a test from a marker run. `--strict-markers` turns an unregistered marker into an error. Markers must be registered under `markers =` in `pytest.ini`.

**`pytest.ini: unexpected line: '--strict-markers'`.** `pytest.ini` only accepts `name = value` settings. Options that should always be passed go in `addopts`, not on a line of their own.

**Deprecation warning (`PytestRemovedIn10Warning` about `base_url`).** A warning means something still works but is planned to change. This one came from pytest-playwright, not from the test code. The fix was to install `pytest-base-url`, not to hide the warning with `filterwarnings`. If a warning's file path points inside `site-packages` or `.venv`, it usually comes from a library.

**Dependency drift / "works on my machine".** A package installed locally but missing from `requirements.txt` passes locally and fails in CI, often with `ModuleNotFoundError`. CI installs only what `requirements.txt` lists. `pip install -r requirements.txt` installs anything missing and leaves packages that are already installed.

**YAML indentation error.** YAML uses spaces, not tabs, to show structure. Each step under `steps:` starts with `- `. A step's other keys line up under the text after the hyphen. Adding `- name: Run tests` above an existing `- run: pytest` creates two steps. The `run` line should lose its hyphen and belong to the named step.

**Skipped upload after a failure.** GitHub Actions skips later steps once one step fails. The artifact upload uses `if: always()` so the report and screenshots are still saved when tests fail.

**Content negotiation / HTTP 418.** Opening a Restful Booker URL in a browser can return `418 I'm a Teapot`. The browser asks for HTML. The API only returns JSON, and refuses with 418. `requests` accepts any format by default, so the tests get JSON. The `Accept` header is what the client asks for. `Content-Type` is what was actually sent.

**Shared test data dependency.** Restful Booker is public. A test that depends on booking `1` can fail because someone else changed or deleted it. That is a common cause of flaky tests. Each test that needs a booking creates its own.

**Test data pollution, and a silent teardown failure.** `created_booking` deletes its booking after `yield`. At first the fixture did not list `auth_token` as a parameter, so `auth_token` was the fixture function, not the token. The cleanup delete failed, and nothing checked it, so the tests still passed and bookings were left behind. The fix was `def created_booking(auth_token):` and an assertion on the cleanup response. `201` means deleted now. `405` means the test had already deleted it.

**Hardcoded credentials.** A password written in the code stays in Git history after it is deleted. The login now reads `os.environ[...]`. Locally the values are in the terminal or in `.env`. In CI they are GitHub Secrets, passed in with `env:` on the test step.

**Missing environment variables in the Testing panel.** `$env:` only lasts for that terminal session. Right-clicking a test, or using the Testing panel, starts pytest outside that terminal, so the variables are missing and setup fails with `KeyError`. A `.env` file in the project root supplies them to the panel.

**Status code quirks on Restful Booker.** Creating a booking returns `200`, where REST convention is `201 Created`. Deleting returns `201`, where convention is `200` or `204`. A missing field on create returns `500`, where a well-built API should return `400 Bad Request`. That last one is missing input validation: the server crashed instead of rejecting bad input. The tests assert what the API actually does, and in a real job these would be raised with the developers.

## Interview questions this project covers

**What is the Page Object Model?** Each page has a class that holds its locators and actions. Tests call those methods instead of repeating selectors. When the page changes, you update one class.

**What is `conftest.py`, and how do you share setup between tests?** Pytest loads `conftest.py` automatically. Fixtures defined there can be used by any test in that folder and below, by naming the fixture as a test argument.

**What is a fixture, and how is it different from a decorator?** A fixture is a setup function that pytest calls when a test asks for it by name. A decorator is an `@` label that changes how a function is treated, such as `@pytest.fixture`, `@pytest.mark.smoke`, or `@pytest.mark.parametrize`.

**How do you do setup and teardown in pytest?** Use a fixture with `yield`. Code before `yield` is setup. Code after `yield` is teardown, and it runs even if the test fails. The fixture only runs for tests that request it.

**What is fixture scope?** Scope controls how often a fixture runs: once per test (`function`), once per file (`module`), or once per run (`session`). A wider-scoped fixture cannot use a narrower-scoped one.

**What is a flaky test?** A test that passes and fails without a code change. Causes seen here include timing, and depending on data you did not create. The fix is to remove the timing or data dependency, not to rerun until it passes.

**What is a strict mode violation?** Playwright requires exactly one match for an action or an `expect`. If several elements match, it fails instead of guessing. Fix it with a more specific locator, or use `.first`, `.nth`, `.filter`, or `to_have_count` when several matches are expected.

**How do you keep API tests independent?** Create the data the test needs, and delete it afterwards. Do not rely on records that other people can change.

**PUT vs PATCH?** `PUT` replaces the whole record, so every field has to be sent. `PATCH` changes only the fields you send. The update test checks that `firstname` changed and `lastname` stayed the same.

**Which status codes do you check?** `200` OK, `201` Created, `204` No Content, `400` Bad Request, `401` Unauthorized, `403` Forbidden, `404` Not Found, `500` server error. Also know that an API's real behaviour can differ from REST convention.

**401 vs 403?** `401` means the server does not know who you are. `403` means it knows, and you are not allowed. Restful Booker returns `403` for a bad token.

**4xx vs 5xx?** `4xx` means the request was wrong. `5xx` means the server failed. A `500` caused only by missing fields is a server bug.

**What headers have you used?** `Accept` (format the client wants), `Content-Type` (format of the body), and `Authorization` or a cookie for auth. Restful Booker expects the token as `Cookie: token=...`. Many APIs use `Authorization: Bearer <token>`.

**What is data-driven testing?** One test runs once for each data set, using `@pytest.mark.parametrize`. Adding a case means adding a row. The data appears in the test name, so a failure shows which row failed.

**How do you handle test data?** Keep data separate from test logic, for example in a JSON file, and load it with `pathlib` from the test file's location so the path works from any folder, including CI.

**How do you handle credentials in an automation framework?** Read them from environment variables locally and from CI secrets. Never commit them. GitHub masks secret values in logs, but tests still should not print passwords.

**How long do CI artifacts last?** They are temporary. The default is 90 days, and `retention-days` can shorten that. The report and the screenshots are in the same artifact, so they expire together. Anything needed longer is downloaded or stored elsewhere.

**Why `if: always()` on the upload step?** So the report is uploaded even when tests fail, which is when it is most useful.

**Why not rename the `ui-tests` job?** Branch protection requires a check named `ui-tests`. Renaming the job would leave pull requests waiting for a check that never reports, unless the protection rule is updated at the same time.

## Habits used in this repo

- Work on a branch, open a pull request, merge only when `ui-tests` is green, then delete the merged branch and sync `main`.
- Keep tests independent. Do not enforce test order.
- Prefer a specific locator over a sleep.
- Assert on cleanup, not only on the test itself.
