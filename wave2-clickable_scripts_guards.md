# `clickable_scripts_guards`

The two scripts that collect clickable elements no longer throw on an SVG element with `href`, or on an
input.

- Review item: none (not among the 22 review items)
- Branch: https://github.com/samir-mahendra/qweb/tree/clickable_scripts_guards
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...clickable_scripts_guards
- Needs: nothing

## What

- `get_clickable.js` skips an element that has no `innerText`.
- `get_clickable_from_shadow_dom.js` takes the value of an input as its text, as `get_clickable.js`
  does.

The code change is 6 lines in the two scripts.

## Why

The text keywords look for a clickable element with the text first, and for any element with the text
only when that finds nothing. Both scripts of the first step have a line that throws.

**`get_clickable.js`** selects `[href]` among others and calls `text.trim()` on each element's
`innerText`. An SVG element with `href`, such as `<use href="#icon">` or an `<a>` inside an `<svg>`, has
no `innerText`. The script throws a `TypeError`, `get_all_text_elements` catches it and logs "Syntax
might be invalid" at debug level, and the search for clickable elements is dropped for the whole page.
`ClickText  Save` then takes the first element with the text "Save", which can be a heading or a label
and not the button. One SVG icon anywhere on the page is enough.

**`get_clickable_from_shadow_dom.js`** has this line:

```js
if (node.tagName.toLowerCase() == "input" && node.type("radio")) {
```

`node.type` is a string, so the call throws for every input. The `try` around it swallows the error, and
the input is left out. With `ShadowDOM` on, an `<input type="submit" value="Send">` is never among the
clickable elements, and a plain text "Send" earlier on the page is clicked.

## What does not change

- On a page with no such SVG element, `get_clickable.js` returns what it returned before.
- Elements other than inputs are matched in the shadow DOM script as before.

## What does change, besides the fix

- On a page with an SVG `href` element, the text keywords get their clickable-first choice back. Where
  a test passed because the first element with the text happened to be the right one, nothing changes.
  Where a text is on the page both as a plain text and as a button, the button is now chosen, as on any
  other page.

## Reproduce

`test/resources/clickable_guards.html` has "Save" as a plain text and as a button, "Send" as a plain
text and as a submit input, and one SVG icon drawn with `<use href>`.

| | `clickable_guards.robot` |
|---|---|
| `master` (46c0e47) | 1 of 3 pass |
| This branch | 3 of 3 pass |

On `master`, `ClickText  Save` with `ShadowDOM` off and `ClickText  Send` with `ShadowDOM` on both click
the plain text. `ClickText  Save` with `ShadowDOM` on passes on both.

```
cd test && python -m robot -v BROWSER:chrome -s clickable_guards acceptance
```

## Tests

- Unit: `test/unit/test_clickable_scripts.py`, 4 new tests that run the two scripts under node against
  stub nodes (skipped when node is not installed). On `master` 3 of them fail. The unit suite is 140 of
  140.
- Acceptance: `clickable_guards.robot`, 3 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 514 of 514. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
