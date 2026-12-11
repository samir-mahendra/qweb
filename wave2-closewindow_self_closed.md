# `closewindow_self_closed`

`CloseWindow` does not close another window when the current one has already closed itself.

- Review item: none (not among the 22 review items)
- Branch: https://github.com/samir-mahendra/qweb/tree/closewindow_self_closed
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...closewindow_self_closed
- Needs: nothing

## What

`CloseWindow` first asks whether the current window is still among the open ones. If it is not, the
keyword closes nothing, switches to the last open window, and logs that the current window was already
closed.

The code change is 20 lines in `QWeb/keywords/window.py`.

## Why

A popup can close itself: a lookup window does so when a row is picked, a login window when it is done.
The driver is then still on the handle of the window that is gone.

`CloseWindow` at that point does one of two things today:

- **One window is left.** The keyword takes the "only one tab" path: it removes the browser from QWeb's
  cache and calls `driver.close()`. That call fails with `NoSuchWindowException`, and every later
  keyword fails with "No browser open". The test loses its browser on a step that had nothing to do.
- **Several windows are left.** The keyword asks for the current handle and fails with
  `NoSuchWindowException`.

A test written against a popup that sometimes closes itself and sometimes waits for the user cannot use
`CloseWindow` safely. The existing test "Self Closing PopUp" in `window.robot` shows the pattern that
works today, `SwitchWindow` back to the main window. This change makes `CloseWindow` safe in the same
place.

The case I met is the reference lookup window of ServiceNow's classic interface, which closes itself
when a row is picked.

## What does not change

- `CloseWindow` on a window that is open closes it and moves to the neighbouring window, as before.
- `CloseWindow` on the only window closes it and removes the browser from the cache, as before.

## Reproduce

`test/acceptance/parallel/closewindow_self_closed.robot` uses the existing `window.html`, whose popup
has a "Close" button that calls `window.close()`.

| | `closewindow_self_closed.robot` |
|---|---|
| `master` (46c0e47) | 1 of 2 pass |
| This branch | 2 of 2 pass |

On `master` the test of the popup that closed itself fails with `NoSuchWindowException: no such window:
target window already closed`, and the browser is gone from QWeb's cache after it. The test of an open
popup passes on both.

```
cd test && python -m robot -v BROWSER:chrome -s closewindow_self_closed acceptance
```

## Tests

- Unit: `test/unit/test_close_window_self_closed.py`, 5 new tests. On `master` 3 of them fail. The unit
  suite is 141 of 141.
- Acceptance: `closewindow_self_closed.robot`, 2 new tests, as above. I ran them on Chrome only.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 513 of 513. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
