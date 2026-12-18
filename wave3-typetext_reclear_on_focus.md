# `typetext_reclear_on_focus`

`TypeText` clears a second time when the field has put its old value back on focus. A field that keeps
the first clear is written as before.

- Review item: 8
- Branch: https://github.com/samir-mahendra/qweb/tree/typetext_reclear_on_focus
- Changes against the branch it needs: https://github.com/samir-mahendra/qweb/compare/typetext_clear_input_event...typetext_reclear_on_focus
- Needs: `typetext_clear_input_event`. Both change the same lines of the script clear.

## What

After the script clear, `InputHandler.write` now does three things, in a new method
`_clear_again_after_focus`:

1. It takes the focus step that `send_keys` is about to take, with keys that type nothing
   (`send_keys("")`).
2. It looks whether the field has a value again. If so, it clears it again.
3. If the field has the focus and there is text to type, the text goes to the focused field by keyboard
   actions (`ActionChains(driver).send_keys(text)`), not by `send_keys` on the element.

The code change is 67 lines in `QWeb/internal/input_handler.py`, against the branch this one needs.

## Why

Some components update their copy of the value only from `change` events, and write the copy back into
the field when the field takes the focus. The date fields of Salesforce's Aura and Lightning components
do this.

- The script clear changes nothing such a component knows about. `send_keys` then focuses the field,
  the old value is back, and the typed text lands after it: `12 Dec 202513 Dec 2025`. `TypeText` passes.
- A clear key that works on the platform cures part of this, and the script has to set it. On Chrome
  the field then ends with the typed text in most runs, but the page gets a `change` with an empty value between
  the key clear and the text. On Firefox some cases still end with a wrong value. The figures are under
  "Reproduce".
- Step 3 exists because of the fields in a shadow tree. For such a field the document names the host
  as its active element, so chromedriver's `send_keys` blurs and focuses the field on every call,
  focused or not. After the second clear, one more `send_keys` on the element would bring the value
  back once more.

The second clear sends `input` but no `change` when text follows. A `change` with an empty value is a
commit, and a page can act on it. I met a form that blanks a time field when its date is committed
empty, and later fills it with the current time. The keys that follow commit the new value themselves.

## What does not change

- A field that kept the first clear: step 2 finds it empty and does nothing, and the text goes through
  `send_keys` on the element as before. The order of events on a plain input is the same as on the
  branch this one needs.
- `clear_key`: none of this runs.
- An editable element: none of this runs.
- A field that refuses the focus step (disabled, not interactable): the write goes on as before and
  raises what it raised before.
- `InputMethod javascript` and `raw` keep their writer.
- Typing an empty value still commits it: there the second clear does send `change`.

## What does change

- Every `TypeText` on an input without a clear key takes one more `send_keys` call with no keys, and
  up to three short scripts. The field takes the focus at that call, a moment earlier than before.
- When the document does not have the focus (a page nothing has touched yet), the focus step is a lone
  Shift key, because such a document fires no focus event until a real key arrives. The field sees a
  `keydown` and a `keyup` for Shift.
- A field that restored its value gets its text from keyboard actions. They type into whatever has the
  focus, which the code has just checked is the field.

## Reproduce

`test/resources/change_model_input.html` has such a component four times: around a pre-filled input and
an empty one, around an input in a shadow tree that writes its copy back a moment after the focus
events, and around the same with a time field that the page blanks when the date is committed empty. A
plain input is there too.

| | `change_model_input.robot` |
|---|---|
| `master` (46c0e47) | 2 of 10 pass |
| The branch this one needs | 2 of 10 pass |
| This branch | 10 of 10 pass |

The two that pass without this branch are the empty field and the plain input. The others end with
`12 Dec 202513 Dec 2025`, or with `12 Dec 2025` when an empty value is typed.

With a clear key set (`SetConfig  ClearKey  ...`) on `master` (451bf17), and on this branch without one,
tests that pass of the 10:

| | `master`, default clear | `master`, clear key | This branch |
|---|---|---|---|
| Chrome 157, macOS | 2 | 9 (7 in one run of seven) | 10 |
| Chrome 157, Linux | 2 | 9 | 10 |
| Edge, macOS | 2 | 8 or 9 (four runs) | 10 |
| Firefox 140, macOS | 2 | 7 (four runs) | 10 |
| Firefox 140, Linux | 2 | 5 | 10 |

- The key is `{CONTROL + a + DELETE}` on Linux and `{COMMAND + a + NULL + DELETE}` on macOS.
- On Chrome and Edge the test that fails with the key is "Typing a restored field does not commit the
  empty value on the way": the page blanks its time field. On Edge the first test on a shadow-tree
  field failed too in three of the four runs.
- On Firefox the tests that fail are the ones that type an empty value (macOS), and those on the
  fields in a shadow tree (Linux).

**Corrected on 18 December 2026.** This page said before: "A clear key does not cure it ... 6 of the 10
still fail". I had measured that on macOS with `{COMMAND + a + DELETE}`. That key clears nothing there,
because Command is still down when DELETE is sent. With the modifier released first (`NULL`) the key
clears.

```
cd test && python -m robot -v BROWSER:chrome -s change_model_input acceptance
```

## Tests

- Unit: `test/unit/test_input_reclear.py`, 10 new tests: a restored field with text, an empty value, a
  field without the focus, a field that kept the clear (focused or not), the focus step in a focused
  document and in one without focus, a field that refuses the focus step, another input method, and a
  clear key. The unit suite is 151 of 151 (136 on `master`, 5 from the branch this one needs, 10 here).
- Acceptance: `change_model_input.robot`, 10 new tests, as above. `controlled_input.robot` of the branch
  this one needs passes 7 of 7 here.
- On Firefox 140 and Edge (macOS) and on Chrome 157 and Firefox 140 (Linux): `change_model_input.robot`
  10 of 10 and `controlled_input.robot` 7 of 7, as on Chrome on macOS.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 528 of 528. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
