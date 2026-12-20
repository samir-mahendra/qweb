# `checkbox_hidden_native_input`

`ClickCheckbox <text>` finds a native checkbox that is hidden while the box drawn for it is visible.

- Review item: 2
- Branch: https://github.com/samir-mahendra/qweb/tree/checkbox_hidden_native_input
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...checkbox_hidden_native_input
- Needs: nothing

## What

A styled checkbox is often a native `<input type="checkbox">` with `display: none`, under a box that
the page draws. The visibility filter drops that input, so the checkbox finders never return it.

The finders now keep such an input when one of these passes the same visibility filter:

- its label (`input.labels`), or
- its parent, when the parent is only the drawn box: it has no text and holds no other control
  (`input`, `button`, `select`, `textarea`, `a`, `role="checkbox"`).

That element is the input's surface. It is used in two places:

- The finder returns it as its second element. `checkbox_set` already clicks that element when the
  input refuses the click, so the click goes to the box a user clicks. `actions.py` is not touched.
- Where the nearest checkbox to a text is searched, the hidden input is measured by its surface,
  because it has no box of its own.

The code change is 118 lines added and 13 removed in `QWeb/internal/checkbox.py`.

## Why

Today `ClickCheckbox <text>` on such a row does not fail. It finds no checkbox near the text, falls
back to the nearest visible checkbox on the page, and ticks that one. On the test page
`ClickCheckbox  ALPHA-100  on` passes and ticks "Remember me", four headings further down.

The rows I need it for are the lines of a quote editor: each row is a component with a shadow root, a
hidden input under a drawn box, and a product code as the only text.

## What does not change

- A page whose checkboxes are visible. The visibility filter's own list comes first, in its own
  order, so an `index` or an `anchor` that works today picks the same checkbox.
- A hidden input beside a visible checkbox in the same parent, and a hidden input in a form among
  other controls. Both are in your `checkbox.html`, and neither is offered.
- An input of one pixel. The filter already counts it as visible, and #233 handles its click.
- `visibility=False` on the call: the filter decides alone, as before.

## What does change

- `ClickCheckbox <text>` near a hidden input with a visible box now acts on that input. A test that
  passed because the keyword ticked another checkbox will tick this one.
- When some checkboxes of a page are visible and some are hidden under a box, the hidden ones count
  after the visible ones for `index`, not in page order.
- Inside a shadow root this needs `CssSelectors` on, which is the default. With it off the checkboxes
  are searched by XPath, which does not enter shadow roots, as today.

## Time

Your `checkbox.robot`, its 28 `ClickCheckbox` calls, median of five rounds each, headless Chrome 157:
9.93 s on `master`, 9.98 s on this branch. That page has hidden checkboxes, so the new look at their
labels and parents runs there.

## Reproduce

`test/resources/checkbox_hidden.html` has rows with a hidden input under a drawn box, in the page and
in shadow roots, a hidden input with a visible label, a plain checkbox, and a row that is not shown.
The page toggles the input when the box is clicked, and a status line names the last box toggled.

| | `checkbox_hidden.robot` |
|---|---|
| `master` (46c0e47) | 2 of 7 pass |
| This branch | 7 of 7 pass |

On `master` the five tests with a hidden input fail at the status line: the keyword has passed and
ticked "Remember me". The plain checkbox and the row that is not shown pass on both.

```
cd test && python -m robot -v BROWSER:chrome -s checkbox_hidden acceptance
```

## Tests

- Unit: `test/unit/test_checkbox_hidden_finder.py`, 14 new tests. The unit suite is 150 of 150.
- Acceptance: `checkbox_hidden.robot`, 7 new tests, as above. Your `checkbox.robot` is 17 of 17.
- Whole acceptance suite (macOS, Chrome 157, headless, the tag exclusions of the macOS job): 518 tests, 510 pass. On `master`: 511 tests, 503 pass. Compared test by test, the 511 give the same results, and the 7 new ones pass. The 8 that fail on both are the ones that fail on `master` when the run is headless (five `Browser Windowed` tests, "Locate dropdowns with anchor", "Verify Input Handler" and "Chrome shadow DOM").
- `mypy`, `ruff check`, `ruff format`, `flake8` and `pylint` on the touched file: the same output as on
  `master` (Python 3.11, the versions of `requirements_test.txt`).
