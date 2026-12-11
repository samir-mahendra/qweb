# `typetext_clear_input_event`

`TypeText` announces its clear with an `input` event, so a field whose component keeps its own copy of
the value learns that it was cleared.

- Review item: 8
- Branch: https://github.com/samir-mahendra/qweb/tree/typetext_clear_input_event
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...typetext_clear_input_event
- Needs: nothing

## What

When no clear key is set, `InputHandler.write` clears the field by script before it types. That script
now also dispatches one `input` event on the field:

```
arguments[0].value = ""; arguments[0].dispatchEvent(new InputEvent('input', {bubbles: true, composed: true}));
```

The clear of an editable element (`innerText=""`) gets the same event.

The code change is 15 lines in `QWeb/internal/input_handler.py`.

## Why

Many components keep their own copy of a field's value and update it from `input` events (a
"controlled" input in several component frameworks). They draw the field from the copy again when they
render.

The script clear sends no event, so the copy still holds the old value. On the first key the component
draws the field from its copy, the old value is back, and the typed text lands after it:
`OldValueNewValue`. `TypeText` passes. The wrong value shows up steps later, or not at all.

## What does not change

- The clear still sends no `focus`, `blur` or `change` event. The comment above it says the script
  clear exists to keep focus events away until `send_keys`, and that holds.
- With `clear_key` the clear is done by keys, as before, and no script runs.
- A plain input ends with the same value as before.

## What does change

- Every `TypeText` without a clear key now gives the field one `input` event with an empty value, before
  the field is focused. A page that acts on each `input` event (a search that asks the server on every
  key, a "required" message) sees the empty value for a moment, as it would when a user clears the
  field.

## Reproduce

`test/resources/controlled_input.html` has a component that keeps its own copy of the value, updates it
from `input` events and draws the field from it on the next key. The page has it four times: around an
input, around an empty input, around an input in a shadow tree with the listener on the host, and
around an editable element. A plain input lists the events it receives.

| | `controlled_input.robot` |
|---|---|
| `master` (46c0e47) | 2 of 7 pass |
| This branch | 7 of 7 pass |

On `master` the two that pass are the empty field and the plain input. The others end with
`OldValueNewValue`, or with `OldValue` when an empty value is typed.

```
cd test && python -m robot -v BROWSER:chrome -s controlled_input acceptance
```

## Tests

- Unit: `test/unit/test_input_clear_event.py`, 5 new tests. The unit suite is 141 of 141.
- Acceptance: `controlled_input.robot`, 7 new tests, as above. The last one checks the order of events
  on a plain input: `input() focus input(a) input(ab) change blur`.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 518 of 518. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
