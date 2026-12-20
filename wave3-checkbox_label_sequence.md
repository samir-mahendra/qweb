# `checkbox_label_sequence`

When the driver refuses a click on a checkbox input, `ClickCheckbox` clicks the labels of that input,
the nearest first, until the checkbox is in the wanted state.

- Review item: 10
- Branch: https://github.com/samir-mahendra/qweb/tree/checkbox_label_sequence
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...checkbox_label_sequence
- Needs: nothing

## What

`actions.checkbox_set` gets one more step, only on the path where `checkbox_element.click()` has
raised:

- **With a locator element:** it is clicked, as today. Then the state gets up to 0.4 s to change. If
  it has not, the labels are clicked.
- **Without one:** a parent that is a label is clicked, as today. Otherwise the labels are clicked
  before the parent step of #233 and the `.checked` write, which follow only when no label changed
  the state.

The labels are `input.labels`, ordered: a label that wraps the input, then the labels in the input's
parent, then the others. After each click the state gets up to 0.4 s to change, read every 50 ms, and
the first label that changes it ends the sequence.

The code change is 69 added lines and 1 changed one in `QWeb/internal/actions.py`.

## Why

- **The locator is not always what a user clicks.** With `ClickCheckbox <text>` the locator element is
  the text near the checkbox. When the input refuses the click, that text is clicked and nothing more
  happens. If the text is not a label, the checkbox is unchanged and the keyword has passed.
- **One input can have several labels.** A form can give each checkbox a caption that is a label and
  cancels its click, and beside the input the box that a user clicks, a second label. Today the
  `.checked` write ends the sequence there. It sends no event, so the page's own code is never told.
- **The wait.** A component that keeps the state itself sets the input when it draws, after the click
  has returned. Without the wait the next label would be clicked on a box that was about to change,
  and turn it back.

## What does not change

- An input that accepts the click. Nothing is added there: no call, no wait. That is every checkbox
  of your `checkbox.robot`.
- A parent that is a label is clicked once, as before.
- The parent step of #233 and the `.checked` write still follow when no label changes the state.

## What does change

- After a refused click and a locator click that changed the state, one more read of the state.
- After a refused click that nothing has answered, up to 0.4 s before the first label is clicked, and
  up to 0.4 s after each label that changes nothing.
- A test that passed with the checkbox unchanged, because the text beside it was clicked, now clicks
  the label and changes it.

## Time

Your `checkbox.robot`, the `ClickCheckbox` calls, median of five rounds each, headless Chrome 157:

| | `master` (46c0e47) | This branch |
|---|---|---|
| The 28 `ClickCheckbox` calls, sum of the medians | 9.93 s | 9.95 s |
| A plain call (`ClickCheckbox  I have a bike  on`) | 73 ms | 75 ms |

The largest difference of one call is 22 ms, on a call that waits 2 s for a checkbox that is not
there. Every input of that suite accepts the click, so the new step never runs.

## Reproduce

`test/resources/checkbox_labels.html` has checkboxes whose input is one pixel under a box that is a
label, so the driver refuses a click on the input: one with a caption that cancels its click, one
with a text beside it that is no label, one that the page sets 200 ms after the click and that has
two box labels, and a plain checkbox. A status line names the last change.

| | `checkbox_labels.robot` |
|---|---|
| `master` (46c0e47) | 1 of 4 pass |
| This branch | 4 of 4 pass |

On `master` the three tests of a refused click fail at the status line: the keyword has passed, and
the page was never told of a change. The plain checkbox passes on both.

```
cd test && python -m robot -v BROWSER:chrome -s checkbox_labels acceptance
```

## Tests

- Unit: `test/unit/test_checkbox_labels.py`, 12 new tests. In `test_checkbox_set.py` the helper now
  says that its input has no labels; its tests are unchanged. The unit suite is 148 of 148.
- Acceptance: `checkbox_labels.robot`, 4 new tests, as above. Your `checkbox.robot` is 17 of 17.
- Whole acceptance suite (macOS, Chrome 157, headless, the tag exclusions of the macOS job): 515 tests, 507 pass. On `master`: 511 tests, 503 pass. Compared test by test, the 511 give the same results, and the 4 new ones pass. The 8 that fail on both are the ones that fail on `master` when the run is headless (five `Browser Windowed` tests, "Locate dropdowns with anchor", "Verify Input Handler" and "Chrome shadow DOM").
- `mypy`, `ruff check`, `ruff format`, `flake8` and `pylint` on the touched file: the same output as on
  `master` (Python 3.11, the versions of `requirements_test.txt`).
