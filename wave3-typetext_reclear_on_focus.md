# `typetext_reclear_on_focus`

`TypeText` clears a second time when the field has put its old value back on focus. A field that keeps
the first clear, and is not in a shadow tree, is written as before.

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
3. The text goes to the focused field by keyboard actions (`ActionChains(driver).send_keys(text)`),
   not by `send_keys` on the element, when the field has the focus and one of two things is true: the
   value had come back in step 2, or the driver would focus the field again at the next `send_keys`. It
   would when the document names something else as its active element, as it does for a field in a
   shadow tree.

The code change is 78 lines in `QWeb/internal/input_handler.py`, against the branch this one needs.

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
- The value can also come back one call later, where step 2 cannot see it. A component that shows what
  `input` reports keeps the clear on screen through the focus step, and shows its committed value
  again at the next blur. That blur is the one the next `send_keys` makes. So for a field in a shadow
  tree step 3 does not depend on what step 2 saw.

The second clear sends `input` but no `change` when text follows. A `change` with an empty value is a
commit, and a page can act on it. I met a form that blanks a time field when its date is committed
empty, and later fills it with the current time. The keys that follow commit the new value themselves.

## What does not change

- A field that kept the first clear and is the document's active element, which is every focused field
  outside a shadow tree: step 2 finds it empty and does nothing, and the text goes through `send_keys`
  on the element as before. The order of events on a plain input is the same as on the branch this one
  needs.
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
- A field that restored its value, and every focused field in a shadow tree, gets its text from
  keyboard actions. They type into whatever has the focus, which the code has just checked is the
  field.

## Reproduce

`test/resources/change_model_input.html` has such a component five times: around a pre-filled input and
an empty one, around an input in a shadow tree that writes its copy back a moment after the focus
events, around the same with a time field that the page blanks when the date is committed empty, and
around an input in a shadow tree that shows its committed value again at blur, also with a time field.
A plain input is there too.

On Chrome 157, macOS:

| | `change_model_input.robot` |
|---|---|
| `master` (451bf17) | 2 of 12 pass |
| The branch this one needs | 3 of 12 pass |
| This branch | 12 of 12 pass |

The two that pass on `master` are the empty field and the plain input. The others end with
`12 Dec 202513 Dec 2025`, or with `12 Dec 2025` when an empty value is typed.
The third that passes on the branch this one needs is the blur case without `ClickToFocus`: its `input`
event keeps the clear on screen, and one `send_keys` call then types into an empty field. With
`ClickToFocus` on, the same field ends with both dates there.

With a clear key set (`SetConfig  ClearKey  ...`) on `master` (451bf17), and on this branch without one,
tests that pass of the 12:

| | `master`, default clear | `master`, clear key | This branch |
|---|---|---|---|
| Chrome 157, macOS | 2 | 9 (three runs) | 12 |
| Chrome 157, Linux | 2 | 9 | 12 |
| Edge, macOS | 2 | 8 or 9 (three runs) | 12 |
| Firefox 140, macOS | 3 | 9 (three runs) | 12 |
| Firefox 140, Linux | 3 | 7 | 12 |

- The key is `{CONTROL + a + DELETE}` on Linux and `{COMMAND + a + NULL + DELETE}` on macOS.
- On Chrome and Edge the tests that fail with the key are the three that read the time field next to
  the date. The date is right, and the page has blanked the time, because the key clear commits the
  empty value. On Edge one more test on a shadow-tree field failed in two of the three runs.
- On Firefox the tests that fail with the key are the three that type an empty value (macOS), and five
  on the fields in a shadow tree (Linux).
- On Firefox the third test that passes on `master` is the blur case with `ClickToFocus` on.

**Corrected on 18 December 2026.** This page said before: "A clear key does not cure it ... 6 of the 10
still fail". I had measured that on macOS with `{COMMAND + a + DELETE}`. That key clears nothing there,
because Command is still down when DELETE is sent. With the modifier released first (`NULL`) the key
clears.

**Changed on 19 December 2026.** Step 3 ran only when step 2 had seen the value come back. A date field
in a shadow tree that shows its committed value again at blur then ended with both dates, or empty. The
page has that field now, with two tests, and step 3 covers it. The branch is still one commit, so its
head changed. The figures on this page are measured again on the 12 tests.

```
cd test && python -m robot -v BROWSER:chrome -s change_model_input acceptance
```

## Tests

- Unit: `test/unit/test_input_reclear.py`, 12 new tests: a restored field with text, an empty value, a
  field without the focus, a field that kept the clear (focused or not), a field the driver would
  focus again (with and without the focus), the focus step in a focused document and in one without
  focus, a field that refuses the focus step, another input method, and a clear key. The unit suite is
  153 of 153 (136 on `master`, 5 from the branch this one needs, 12 here).
- Acceptance: `change_model_input.robot`, 12 new tests, as above. `controlled_input.robot` of the branch
  this one needs passes 7 of 7 here, and `self_repairing_input.robot` 4 of 4.
- On Firefox 140 and Edge (macOS) and on Chrome 157 and Firefox 140 (Linux): `change_model_input.robot`
  12 of 12, `controlled_input.robot` 7 of 7 and `self_repairing_input.robot` 4 of 4, as on Chrome on
  macOS.
- Whole acceptance suite (macOS, Chrome 157, headless, the tag exclusions of the macOS job): every test
  of `master` has the same result as on `master`, and the 19 new tests pass. Headless, 8 tests fail on
  both (5 of `browser_windowed.robot` and one each of `dropdown.robot`, `input_headless.robot` and
  `shadow_dom.robot`). Headed, before the change of 19 December: 528 of 528, on `master` 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
