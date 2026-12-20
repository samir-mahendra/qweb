# `monitor_page_load_setting`

> **Withdrawn on 17 December 2026.** You chose `first_wait_after_load` with a verify after `GoTo`, and no new
> setting. The branch and this page stay as I sent them.

A setting, `MonitorPageLoad`, off by default. With it on, Chrome and Edge install the request monitor
when a document starts, so the first keyword after a load waits for the requests of the load.

- Review item: 4
- Branch: https://github.com/samir-mahendra/qweb/tree/monitor_page_load_setting
- Changes against the branch it needs: https://github.com/samir-mahendra/qweb/compare/monitor_sync_xhr_pending...monitor_page_load_setting
- Needs: `monitor_sync_xhr_pending`. With the monitor present during the load, a synchronous request the
  page sends while it loads would be counted and never uncounted. This branch contains that one and adds
  one commit.
- It does not need your branch `improve_waits_on_click_click_click_pattern`. It merges with it, and with
  my three branches on it, without a conflict.
- It replaces `monitor_at_document_start`. What is different is listed below.

## What

- A new setting: `SetConfig  MonitorPageLoad  True`. The default is `False`. The name is yours to choose.
- With it on, `xhr.register_monitor_at_document_start()` registers `install_monitor.js` with the browser
  as a script to run at the start of every document (CDP `Page.addScriptToEvaluateOnNewDocument`).
- It is called in three places: `OpenBrowser` and `GoTo`, before they load the page, and
  `setup_xhr_monitor()`, which every wait calls.
- The browser keeps such a script per window. So each window is registered on its own, when a keyword
  first runs in it.
- The setting can be changed while a browser is open, and takes effect with the next keyword. Switched
  off, the script is taken out of the window again (`Page.removeScriptToEvaluateOnNewDocument`).
- The monitor script is unchanged. It already returns at once when it finds itself installed, so the
  install at the first wait still runs and does nothing.

The code change is 112 added lines and 1 changed one: 108 in `QWeb/internal/xhr.py`, 2 each in
`keywords/browser.py` and `keywords/window.py`, 1 in `internal/config_defaults.py`. The setting is
documented in the `SetConfig` docstring (36 lines) and in `docs/reference/configuration.md` (one row).

## Why

The first keyword after a load does not wait for the requests of the load. The monitor is installed by
that keyword's own wait and counts only what starts after it. The wait checks the network once, right
after the install, and goes on to the DOM check.

Many pages send their data requests while they load and build their form when the answers arrive, after
the load event. On such a page the first keyword after `GoTo` acts on a form that is still being built.

With the monitor there from the start of the document, the wait sees those requests from the first one,
including one that is already in flight when the load ends. `first_wait_after_load` cannot see that one.

## What does not change

- **With the setting off, nothing.** No script is registered and no DevTools command is sent.
- **Firefox, Safari and remote drivers:** the setting changes nothing there. The browser refuses the
  command, QWeb writes one debug line per session, and the monitor is installed at the first wait.
- With `WaitStrategy legacy` nothing is registered.
- The first document of a browser that QWeb attached to (`BROWSER_REUSE`) is already loaded. It gets the
  monitor at its first wait, and later documents get it at their start.

## What does change with the setting on

- **The first keyword on a page waits for the page's load requests.** That is the purpose, and whoever
  switches the setting on has asked for it. On my test page it is the 1.5 s of the page's one request.
- **A request that the page starts while it loads and holds open** is counted, as one started after the
  first keyword already is today. The existing `long-polling` exception applies to both.
- **The script runs in every frame of the page,** because that is how the browser applies it. Each frame
  gets its own monitor object. Today a frame gets one when a wait first runs inside it.

## What is different from `monitor_at_document_start`

- **It is a setting, off by default.** That branch did it for every Chromium browser.
- **It is registered per window.** That branch registered once per browser session, so a window opened
  later did not have the script. There is a test for that now.
- **A fault on Firefox is fixed.** In Selenium 4.32 and later every driver object has `execute_cdp_cmd`.
  The check for it in that branch therefore passes on Firefox, the call ends in an `AssertionError`, and
  `OpenBrowser` fails. Here any failure of the command is caught: a debug line, and the session is not
  asked again. The page of that branch said Firefox was unaffected, which was wrong.

## Reproduce

`test/resources/xhr_load/` is a small Flask app, like the one behind `serial/xhr.robot`. Its page sends
a request for its defaults while it loads. The answer takes 1.5 seconds, and then the page draws its form
again.

`test/acceptance/serial/xhr_load.robot` switches the setting on with the browser already open. It has
five tests:

- text typed right after `GoTo` is still there when the page has its data;
- the same right after `OpenBrowser`;
- the monitor is there before the first script of the page;
- a window opened later has it from the start of its documents too;
- with the setting off the monitor is installed by the first wait.

| | `xhr_load.robot` |
|---|---|
| This branch | 5 of 5 pass |

On `master` the setting does not exist, so the suite cannot run there. The first two tests are those of
`monitor_at_document_start`, and on `master` both failed with
`Expected value "Review" didn't match to real value ""`.

The suite carries the `FLASK` tag, so it runs where `serial/xhr.robot` runs. It is also tagged
`PROBLEM_IN_FIREFOX` and `PROBLEM_IN_SAFARI`, because the setting changes nothing in those browsers.

```
cd test && python -m robot -v BROWSER:chrome -s xhr_load acceptance
```

The app listens on port 5010.

## Tests

- Unit: `test/unit/test_xhr_document_start.py`, 16 new tests: off by default, switched on and off with a
  browser open, `ResetConfig`, `WaitStrategy legacy`, no browser open, once per window, each window, each
  session, a browser without CDP, a refused command, the first wait, `GoTo` registering before it loads,
  and the registered source running as a plain script under node (skipped when node is not installed).
  The unit suite is 159 of 159 (136 on `master`, 7 from the branch this one needs, 16 here).
- Acceptance: `xhr_load.robot`, 5 new tests, as above.
- `parallel/alert.robot`, `serial/xhr.robot` and `parallel/sync_xhr.robot` on Chrome 157: 18 of 18 with
  the setting off, and `alert.robot` and `xhr.robot` 16 of 16 with it switched on at the start of every
  suite.
- Merged with your click branch and my three branches on it, the six wait suites (`alert`, `xhr`,
  `sync_xhr`, `xhr_click`, `xhr_chain`, `xhr_load`) pass 28 of 28.
- Firefox 140 with the setting on: `alert.robot` and `xhr.robot` 16 of 16, and one debug line per session
  ("not registered at document start"). That run had your click branch, `click_mark_alert_guard`
  and `first_wait_after_load` merged in.
- Whole acceptance suite (macOS, Chrome 157, headless, the tag exclusions of the macOS job): 505 of 513
  with the setting switched on at the start of every suite, and the same test by test with it off. The 8
  failures also fail on `master` when the run is headless (five `Browser Windowed` tests, "Locate dropdowns with anchor", "Verify Input Handler" and "Chrome shadow DOM"); `master` gives 503 of 511 there,
  and the two more tests are those of `monitor_sync_xhr_pending`. On screen `master` passes 511 of 511. A
  suite that resets its configuration switches the setting off again; I did not count those.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on
  `monitor_sync_xhr_pending` (Python 3.11, the versions of `requirements_test.txt`).
