# `gettext_tag_shadow_dom`

`GetText` with `tag=` matches the attribute value the same way with `ShadowDOM` on as with it off, and a
value that is not found is reported as not found.

- Review item: 11
- Branch: https://github.com/samir-mahendra/qweb/tree/gettext_tag_shadow_dom
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...gettext_tag_shadow_dom
- Needs: nothing

## What

- `get_items_including_shadow_dom` takes `partial_match` from its keyword arguments. Without it the
  match stays exact, so its other callers are not affected.
- `GetText` passes `partial_match`, or the `PartialMatch` setting, on the shadow DOM path, as the light
  DOM path already does.
- `GetText` raises `QWebElementNotFoundError` when no element is at the asked index, on both paths.

The code change is 15 lines in `QWeb/internal/text.py` and `QWeb/keywords/text.py`.

## Why

Two things differ today between `ShadowDOM` on and off for the same call,
`GetText  appName  tag=h1`:

- **The match.** With `ShadowDOM` off the value is matched by `PartialMatch`, so `appName` finds
  `class="appName slds-truncate"`. With `ShadowDOM` on the value must be the whole attribute. The same
  test line finds its element or not depending on a setting that is about something else.
- **The error.** When nothing matches, the keyword indexes an empty list and raises `IndexError`. The
  timeout decorator does not retry that error, so an element that appears half a second later is never
  found, and the log says `list index out of range` instead of naming what was looked for.

The case I met is the application name in the Salesforce Lightning header, a heading with two classes
inside a shadow root.

## What does not change

- With `ShadowDOM` off, a value that is found: the same element as before.
- `partial_match=False` on the call, or `PartialMatch` set to false, still asks for the whole value, on
  both paths.
- Other callers of `get_items_including_shadow_dom` (the item keywords) keep the exact match.

## What does change, besides the fix

- With `ShadowDOM` on and the default `PartialMatch`, `GetText ... tag=` can now match an element whose
  attribute only contains the value. A test that relied on the exact match there can pass
  `partial_match=False`.
- A value that is not found now takes the keyword's timeout before it fails, because the error is
  retried.

## Reproduce

`test/resources/gettext_tag_shadow.html` has a heading with two classes in the light DOM, and two
headings inside a shadow root, one with two classes and one with a single class.

| | `gettext_tag_shadow.robot` |
|---|---|
| `master` (46c0e47) | 2 of 6 pass |
| This branch | 6 of 6 pass |

On `master` the four failures are all `IndexError: list index out of range`: the two partial matches
with `ShadowDOM` on, and the two tests that expect a not-found error.

```
cd test && python -m robot -v BROWSER:chrome -s gettext_tag_shadow acceptance
```

## Tests

- Unit: `test/unit/test_get_text_tag_shadow.py`, 4 new tests. On `master` 2 of them fail. The unit
  suite is 140 of 140.
- Acceptance: `gettext_tag_shadow.robot`, 6 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 517 of 517. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
