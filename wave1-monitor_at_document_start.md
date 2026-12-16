# `monitor_at_document_start`

> **Replaced by [`monitor_page_load_setting`](wave1-monitor_page_load_setting.md).** This branch is left
> as I sent it. Two things on this page are wrong:
>
> - **Firefox.** With Selenium 4.32 or later every driver object has `execute_cdp_cmd`. The check in this
>   branch therefore passes on Firefox, the call ends in an `AssertionError`, and `OpenBrowser` fails.
>   The line below that says Firefox keeps today's behaviour holds only for older Selenium versions.
> - **The case under "Why".** The form's default values do not arrive later and go over the typed text.
>   The keyword acts on a form that is still being built.

On Chromium the request monitor is installed when a document starts, so the wait counts the requests a
page sends while it loads.

- Review item: 4
- Branch: https://github.com/samir-mahendra/qweb/tree/monitor_at_document_start
- Changes against the branch it needs: https://github.com/samir-mahendra/qweb/compare/monitor_sync_xhr_pending...monitor_at_document_start
- Needs: `monitor_sync_xhr_pending`. With the monitor present during the load, a synchronous request the
  page sends while it loads would be counted and never uncounted.

## What

- `xhr.register_monitor_at_document_start()` registers `install_monitor.js` with the browser as a script
  to run at the start of every document (CDP `Page.addScriptToEvaluateOnNewDocument`). It does so once
  per browser session.
- It is called in three places: `OpenBrowser` and `GoTo`, before they load the page, and
  `setup_xhr_monitor()`, so a browser that QWeb attached to is registered at its first wait.
- The monitor script is unchanged. It already returns at once when it finds itself installed, so the
  install at the first wait still runs and does nothing.

The code change is 46 lines in `QWeb/internal/xhr.py` (45 added, 1 changed) and 2 lines each in `keywords/browser.py` and
`keywords/window.py`.

## Why

Today the monitor is installed by the first wait on a page, which is after the `load` event. A request
the page sent before that is not counted, because the monitor was not there when it was sent.

Many pages send their data requests while they load and draw their fields when the answers arrive, after
`load`. On such a page the first keyword after `GoTo` sees `pending` at 0 and a quiet DOM, and runs. Then
the answer arrives and the page draws its form again.

The case I met is a Salesforce Lightning record form. `TypeText` ran right after `GoTo`, the form's
default values arrived a moment later, and the form put its default back over the typed text. The
keyword passed and the test failed several steps later, at the save.

## What does not change

- Firefox, Safari and remote drivers have no `execute_cdp_cmd`. Nothing is registered there, and the
  monitor is installed at the first wait as today.
- If the browser refuses the command, the same: a debug line, and the install at the first wait.
- With `WaitStrategy legacy` nothing is registered.
- A window or tab that the page opens is a new CDP target. It gets the monitor at its first wait, as
  today.
- The first document of a browser that QWeb attached to (`BROWSER_REUSE`) is already loaded. It gets the
  monitor at its first wait, and later documents get it at their start.

## What does change, besides the fix

- **The first keyword on a page waits for the page's load requests.** That is the purpose, and it has a
  price: on a Lightning page I measured about 0.3 to 0.8 seconds of data requests after `load`.
- **A request that the page starts while it loads and holds open** is now counted, as one started after
  the first keyword already is today. The existing `long-polling` exception applies to both.
- **The script runs in every frame of the page,** because that is how the browser applies it. Each frame
  gets its own monitor object. Today a frame gets one when a wait first runs inside it.

## Reproduce

`test/resources/xhr_load/` is a small Flask app, like the one behind `serial/xhr.robot`. Its page sends
a request for its defaults while it loads. The answer takes 1.5 seconds, and then the page draws its form
again.

`test/acceptance/serial/xhr_load.robot` types into the form right after the load and checks that the
text is still there once the defaults have arrived. It does this once after `GoTo` and once after
`OpenBrowser`. A third test asks the page whether the monitor was there before the page's first script.

| | `xhr_load.robot` |
|---|---|
| `master` (46c0e47) | 0 of 3 pass |
| This branch | 3 of 3 pass |

On `master` both typing tests fail with `Expected value "Review" didn't match to real value ""`.

The suite carries the `FLASK` tag, so it runs where `serial/xhr.robot` runs. It is also tagged
`PROBLEM_IN_FIREFOX` and `PROBLEM_IN_SAFARI`, because those browsers keep today's behaviour.

```
cd test && python -m robot -v BROWSER:chrome -s xhr_load acceptance
```

## Tests

- Unit: `test/unit/test_xhr_document_start.py`, 9 new tests: once per session, each session, a browser
  without CDP, a refused command, `WaitStrategy legacy`, no browser open, the first wait, `GoTo`
  registering before it loads, and the registered source running as a plain script under node (skipped
  when node is not installed). The unit suite is 152 of 152 (136 on `master`, 7 from the branch this one
  needs, 9 here).
- Acceptance: `xhr_load.robot`, 3 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 513 of 513. On `master`: 511 of 511. The count is that of the branch this one needs, because `xhr_load.robot` carries the `FLASK` tag, which the macOS job leaves out. I ran it on its own: 3 of 3.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
