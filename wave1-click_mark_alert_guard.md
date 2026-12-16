# `click_mark_alert_guard`

The click mark of your branch `improve_waits_on_click_click_click_pattern` is not written while an alert
is open.

- Review item: 4
- Branch: https://github.com/samir-mahendra/qweb/tree/click_mark_alert_guard
- Changes against your branch: https://github.com/qentinelqi/qweb/compare/improve_waits_on_click_click_click_pattern...samir-mahendra:qweb:click_mark_alert_guard
- Needs: your branch `improve_waits_on_click_click_click_pattern` (`d21f73e`). This branch contains it and
  adds one commit, so a pull request into your branch shows that commit only.

## What

`xhr.mark_click()` first asks whether a native alert, confirm or prompt is showing. If one is, it returns
without running its script.

The question is `switch_to.alert.text`, which reads the alert and does not touch it.

The change is 25 added lines and 2 changed ones in `QWeb/internal/xhr.py`.

## Why

On your branch `mark_click()` runs a script right after every click. When the click has opened an alert,
the driver's default handling of an open dialog dismisses the alert for that script. The alert is gone
before the alert keyword looks, and the keyword fails with "no such alert".

Your acceptance suite shows it. On `d21f73e` 12 tests fail that pass on `master`:

- 10 of the 12 tests of `parallel/alert.robot`;
- "Click Cells Duplicated columns" in `table3.robot`;
- "Numeric anchors as text" in `text_multi.robot`.

## What does not change

- A click that opens no alert writes the mark as on your branch.
- The click rule itself, `mark_click.js` and the wait are untouched.
- The price is one more driver command after each click. On my click test page (the branch
  `click_rule_test_page`) a click that asks for nothing made the next keyword take 0.29 s without the
  guard and 0.29 s with it (one run each).

## Reproduce

No new test page: your own suites are the test.

| | `alert.robot`, `table3.robot`, `text_multi.robot` |
|---|---|
| `master` (46c0e47) | 25 of 25 pass |
| Your branch (d21f73e) | 13 of 25 pass |
| This branch | 25 of 25 pass |

```
cd test && python -m robot -v BROWSER:chrome -s alert -s table3 -s text_multi acceptance
```

## Tests

- No new test. The 12 tests above fail without the change and pass with it.
- Unit suite: 136 of 136, as on your branch.
- Whole acceptance suite (macOS, Chrome 157, headless, the tag exclusions of the macOS job): 503 of
  511, the same test by test as `master` in a headless run. The 8 failures are the same on both (five
  `Browser Windowed` tests, "Locate dropdowns with anchor", "Verify Input Handler" and "Chrome shadow
  DOM"). Your branch on its own gives 491 of 511 there. On screen `master` passes 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on your branch (Python 3.11,
  the versions of `requirements_test.txt`).
