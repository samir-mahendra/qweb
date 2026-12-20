# `click_rule_test_page`

A test page and a suite for the click rule of your branch `improve_waits_on_click_click_click_pattern`.

- Review item: 4
- Branch: https://github.com/samir-mahendra/qweb/tree/click_rule_test_page
- Changes against your branch: https://github.com/qentinelqi/qweb/compare/improve_waits_on_click_click_click_pattern...samir-mahendra:qweb:click_rule_test_page
- Needs: your branch `improve_waits_on_click_click_click_pattern` (`d21f73e`). This branch contains it and
  adds one commit, so a pull request into your branch shows that commit only.

## What

Three new files and no change to QWeb's code:

- `test/resources/xhr_click/xhr_click.html`: a page with a button "Open list B". The click closes the
  menu at once, the request for the list goes out 150 ms later, and the list is drawn when the answer
  arrives a second after that. Both lists have a "New" button.
- `test/resources/xhr_click/xhr_click_app.py`: a small Flask app that serves the page and the list, like
  the one behind `serial/xhr.robot`.
- `test/acceptance/serial/xhr_click.robot`: three tests.

## Why

Your commit has no test. These three tests say what the rule is for and what it must not cost:

- **The keyword after the click meets the list the click asked for.** `ClickText  Open list B`, then
  `ClickText  New`. Without the rule the second click lands on the "New" of the list that is about to go.
- **A click that asks for nothing costs the next keyword little.** The click and a `VerifyText` must take
  under 1.5 s together.
- **The click that focuses a field for typing starts no wait.** With `ClickToFocus True`, two `TypeText`
  keywords must leave the click mark (`window.__xhrMon.watchUntil`) as the last `ClickText` set it.

## What does not change

Nothing in QWeb. The suite carries the `FLASK` tag, so it runs where `serial/xhr.robot` runs.

## Reproduce

| | `xhr_click.robot` |
|---|---|
| `master` (46c0e47), with the three files copied in | 2 of 3 pass, in each of 3 runs |
| Your branch with them, which is this branch | 3 of 3 pass, in each of 3 runs |

On `master` the first test fails with `Unable to find element for locator New opened from List B`: the
"New" that was clicked belonged to list A.

```
cd test && python -m robot -v BROWSER:chrome -s xhr_click acceptance
```

The app listens on port 5011.

## Tests

- `xhr_click.robot`, 3 tests, as above: 3 of 3 on Chrome 157, Firefox 140 and Edge 159, alone and at
  the end of the whole suite in one process. On your branch a click that asks for nothing made the next
  keyword take 0.28 to 0.37 s; on `master` 0.05 to 0.06 s.
- The limit of the rule, measured on this page with other delays in place of the 150 ms: with `RenderWait` at 200 ms a
  request that starts 150 ms after the click is caught (3 of 3) and one that starts 250 ms after it or
  later is missed (0 of 3).
- Unit suite: 136 of 136, as on your branch. No code is touched, so the linters have nothing new.
