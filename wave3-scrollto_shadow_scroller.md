# `scrollto_shadow_scroller`

`ScrollTo` with a locator finds the scroll container when the locator text is inside a shadow root and
the container is outside it.

- Review item: 16
- Branch: https://github.com/samir-mahendra/qweb/tree/scrollto_shadow_scroller
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...scrollto_shadow_scroller
- Needs: nothing

## What

`ScrollTo <text> <locator>` climbs from the locator text to the first element that has more content
than height, and scrolls that. The climb follows `parentNode`. A shadow root has no parent node, so
the climb ended there. From a shadow root it now goes on at the root's host.

The code change is one line in `QWeb/internal/actions.py`, and a comment.

## Why

With the text in a shadow root and the container around the component, no container is found, and the
keyword fails with a script error:

```
QWebDriverError: Message: javascript error: Cannot read properties of null (reading 'scrollTop')
```

## What does not change

- A locator text outside shadow roots, and a container inside the same shadow root as the text. Both
  find the same container as before.
- The steps, the wait between them and `scroll_length`.

## Reproduce

`test/resources/scroll_shadow.html` has two lists whose rows are in a shadow root and are added as the
container is scrolled. One has its container around the component, the other inside the shadow root.

| | `scroll_shadow.robot` |
|---|---|
| `master` (46c0e47) | 1 of 2 pass |
| This branch | 2 of 2 pass |

On `master` the list with the container around the component fails with the error above.

```
cd test && python -m robot -v BROWSER:chrome -s scroll_shadow acceptance
```

## Tests

- Acceptance: `scroll_shadow.robot`, 2 new tests, as above. The change is inside a page script, so it
  has no unit test. The unit suite is 136 of 136.
- Whole acceptance suite (macOS, Chrome 157, headless, the tag exclusions of the macOS job): 513 tests, 505 pass. On `master`: 511 tests, 503 pass. Compared test by test, the 511 give the same results, and the 2 new ones pass. The 8 that fail on both are the ones that fail on `master` when the run is headless (five `Browser Windowed` tests, "Locate dropdowns with anchor", "Verify Input Handler" and "Chrome shadow DOM").
- `mypy`, `ruff check`, `ruff format`, `flake8` and `pylint` on the touched file: the same output as on
  `master` (Python 3.11, the versions of `requirements_test.txt`).
