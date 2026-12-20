# `first_wait_after_load`

The first wait on a document is watched like the wait after a click, so the first keyword after a load
waits for requests that start a moment later.

- Review item: 4
- Branch: https://github.com/samir-mahendra/qweb/tree/first_wait_after_load
- Changes against your branch: https://github.com/qentinelqi/qweb/compare/improve_waits_on_click_click_click_pattern...samir-mahendra:qweb:first_wait_after_load
- Needs: your branch `improve_waits_on_click_click_click_pattern` (`d21f73e`), because it uses that
  branch's click mark. This branch contains it and adds one commit, so a pull request into your branch
  shows that commit only.

## What

When `install_monitor.js` installs the monitor on a document that has none, the new monitor starts with
the click mark (`watchUntil`) set to the time of the install. A mark that a click wrote before the
install is kept.

Your click rule does the rest. It keeps that first wait in the DOM-quiet step for `RenderWait`, and goes
back to the network check when a request starts.

The change is 7 added lines and 1 changed one in `QWeb/internal/js/install_monitor.js`.

## Why

The first keyword after a load does not wait for the requests of the load:

- The monitor is installed by that keyword's own wait. It counts only what starts after the install.
- The wait checks the network once, right after the install, and then goes on to the DOM check.
- From the second keyword on, requests are counted.

So a keyword that acts right after `GoTo` acts on a page that may still be building itself. A verify in
front of it cures that, but by its position: the verify takes the first slot, and the keyword behind it
becomes a second keyword that waits.

A script written by hand usually has such a verify. A recorded script does not.

## What does not change

- The second and later waits on a document: a second install does not move the mark.
- A click mark written before the first wait is kept.
- `master`'s rule for the network check, and your click rule, are untouched.
- No DevTools, no setting, and the same in every browser.

## What does change, besides the fix

- **A page that sends nothing costs the first keyword after the load one `RenderWait`,** as a click that
  asks for nothing does on your branch.
- In my three replay suites it cost nothing measurable in two, and 0.4 s per recording in the third.

## The limit

It works by timing, as the click rule does.

- **A request that is already in flight when the monitor is installed is not seen.** The test page of
  `monitor_page_load_setting` is such a case: one request sent before the load event that takes 1.5 s.
  Text typed right after the load is lost there with this change and without it.
- **A request that starts after the window is missed,** as after a click.

A verify after `GoTo` covers both, as it does today. (`monitor_page_load_setting` closed both on Chrome and
Edge. It is withdrawn.)

## Reproduce

`test/resources/xhr_chain/` is a small Flask app, like the one behind `serial/xhr.robot`. Its page builds
itself with a chain of 15 requests, the first one sent before the load event, each sent when the one
before it is answered, about 1.5 s in all. When the last answer is in, the page draws its form again.

`test/acceptance/serial/xhr_chain.robot` has two tests. One types into the form as the first keyword
after `GoTo`. The other has `VerifyInputElement` in front of the same `TypeText`. Both check that the
text is still there when the page has its data.

| | `xhr_chain.robot` |
|---|---|
| `master` (46c0e47), with the three files copied in | 1 of 2 pass |
| Your branch (d21f73e), with them | 1 of 2 pass |
| This branch | 2 of 2 pass |

Without the change the test that types first fails with
`Expected value "Review" didn't match to real value ""`, and the one with the verify in front passes.

Chrome 157, Firefox 140, Edge 159 and Safari 26.5 all give these counts. On Chrome I ran the three trees as they
are. On the other three browsers "your branch" and "this branch" had `click_mark_alert_guard` and
`monitor_sync_xhr_pending` merged in.

The suite carries the `FLASK` tag, so it runs where `serial/xhr.robot` runs.

```
cd test && python -m robot -v BROWSER:chrome -s xhr_chain acceptance
```

The app listens on port 5013.

## Tests

- Unit: `test/unit/test_install_monitor_first_wait.py`, 3 new tests, run under node (skipped when node is
  not installed): a fresh install writes the mark at the time of the install, a click mark from before
  the install is kept, a second install does not move the mark. The unit suite is 139 of 139 (136 on your
  branch).
- Acceptance: `xhr_chain.robot`, 2 new tests, as above.
- `serial/xhr.robot`: 4 of 4. `parallel/alert.robot`: 2 of 12, the same as on your branch, where a click
  that opens an alert loses it. With `click_mark_alert_guard` merged in, the two suites pass 16 of 16.
- Whole acceptance suite (macOS, Chrome 157, headless, the tag exclusions of the macOS job): 491 of 511,
  the same test by test as your branch on its own. The 20 failures are the 12 that your branch has
  without `click_mark_alert_guard`, and 8 that fail on `master` too when the run is headless (five `Browser Windowed` tests, "Locate dropdowns with anchor", "Verify Input Handler" and "Chrome shadow DOM").
  On screen `master` passes 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on your branch (Python 3.11,
  the versions of `requirements_test.txt`).
