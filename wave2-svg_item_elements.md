# `svg_item_elements`

SVG elements can be found and clicked by the item keywords.

- Review item: none (not among the 22 review items)
- Branch: https://github.com/samir-mahendra/qweb/tree/svg_item_elements
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...svg_item_elements
- Needs: nothing

The branch has two commits, so the second can be left out.

## What

**Commit 1, `fix:` two places where an SVG element was handled as an HTML one.**

- `get_item_elements_from_shadow_dom.js` compares tag names in upper case on both sides.
- `actions.js_click` calls `click()` where the element has it, and dispatches a `click` event where it
  does not.

**Commit 2, `feat:` the shapes of an SVG are among the default item elements.**

- `path`, `circle`, `rect`, `polygon`, `ellipse`, `line`, `polyline` and `g` are added to the default
  set of the CSS search (`_get_item_by_css`) and of the shadow DOM search.

The code change is 12 lines in three files.

## Why

**The tag name.** `node.tagName` is upper case for an HTML element and lower case for an SVG one
(`"svg"`, `"path"`). The script compares it with an upper-case list, so with `ShadowDOM` on an `<svg>` is
never matched, although `"SVG"` is in the list. An icon button inside a shadow root that carries its
label on the `<svg>` cannot be clicked with `ClickItem`. A tag passed with `tag=` is upper-cased too, so
`tag=path` matches nothing either.

**The script click.** When the driver refuses a click, QWeb runs `arguments[0].click()`. Only an HTML
element has that method. On an SVG element the keyword fails with
`javascript error: arguments[0].click is not a function`.

**The default set.** A chart draws its bars and points as shapes inside one `<svg>`, and the label a
test would use (`aria-label`, `title`) is on the shape. Today `ClickItem  March` finds nothing unless
the test adds `tag=rect`.

The case I met is a chart on a ServiceNow dashboard, where a cell of a heat map is a `<path>`.

## What does not change

- HTML elements are matched and clicked as before. `js_click` still calls `click()` on them, so links
  are followed and checkboxes toggle as today.
- The XPath backup search (`_get_item_by_xpath`) is unchanged.

## What does change, besides the fix

- **Commit 2 only:** an item keyword without `tag=` can now match a shape. On a page where the same
  attribute value is on a shape and on another element, both are candidates, and the anchor decides as
  it does between any two matches. This is why it is a commit of its own.

## Reproduce

`test/resources/svg_items.html` has an `<svg>` with a label inside a shadow root, an `<svg>` under a
transparent element, and a small chart of two `<rect>` shapes.

| | `svg_items.robot` |
|---|---|
| `master` (46c0e47) | 1 of 5 pass |
| Commit 1 alone | 3 of 3 pass (the two tests of commit 2 are added with it) |
| This branch | 5 of 5 pass |

On `master`:
- the `<svg>` in the shadow root is not found;
- the covered `<svg>` fails with `arguments[0].click is not a function`;
- the two shapes without `tag=` are not found;
- a shape with `tag=rect` is found, on `master` too.

```
cd test && python -m robot -v BROWSER:chrome -s svg_items acceptance
```

## Tests

- Unit: `test/unit/test_svg_items.py`, 6 new tests, four of them under node (skipped when node is not
  installed). On `master` 5 of them fail. The unit suite is 142 of 142.
- Acceptance: `svg_items.robot`, 5 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 516 of 516. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
