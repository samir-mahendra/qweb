# `typetext_range_input`

`TypeText` on a range input sets the slider to the number given.

- Review item: 8
- Branch: https://github.com/samir-mahendra/qweb/tree/typetext_range_input
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...typetext_range_input
- Needs: nothing

## What

`InputHandler.write` first looks whether the element is an `<input type="range">`. If it is, the value
is assigned to the element and sent with an `input` and then a `change` event, both bubbling and
composed, as a drag sends them. Nothing is cleared, no key is sent, and no line break key follows.

- The browser keeps the value inside `min` and `max` and on a `step`. When the element takes another
  value than the one given, a warning says so: `Range input took '100' for '150' (check min, max and step)`.
- A text that is not a number raises `QWebValueError: A range input takes a number, got 'loud'`.

The code change is 35 lines in `QWeb/internal/input_handler.py`.

## Why

A slider has no text. Today `TypeText  Volume  40` passes and does not set it:

- The script clear, `.value = ""`, puts a slider in the middle of its range. A slider at 20 moves to 50.
- The digit keys that follow do nothing on a slider.

So the keyword passes, and the slider holds neither the old value nor the typed one.

## What does not change

- Every input that is not of type range is written as before. The check is one short script before the
  clear.
- `VerifyInputValue` already reads a slider's value.

## What does change

- `TypeText` on a slider with a text that is not a number now fails. Before, it passed and left the
  slider in the middle.
- No line break key is sent after a slider is set, so the focus stays on it.

## Reproduce

`test/resources/range_input.html` has a slider at 20, a slider that takes only whole tens, a slider in a
shadow tree with the listeners on its host, and a text input. The page lists the values it heard as
`input` and as `change`.

| | `range_input.robot` |
|---|---|
| `master` (46c0e47) | 1 of 8 pass |
| This branch | 8 of 8 pass |

On `master` the one that passes is the text input. In the others the slider is at 50 afterwards,
whatever was typed.

```
cd test && python -m robot -v BROWSER:chrome -s range_input acceptance
```

## Tests

- Unit: `test/unit/test_input_range.py`, 7 new tests. The unit suite is 143 of 143.
- Acceptance: `range_input.robot`, 8 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 518 of 519. On `master`: 511 of 511. The one failure is `External site with shadow DOM`, which loads a page from an outside site and uses no `TypeText`: the page took 54 s of the test's 60 s to load. I ran its suite three more times on `master` and on this branch in turn. It failed once on `master` and twice here, each time on the load of that page.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
