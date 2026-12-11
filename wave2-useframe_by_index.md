# `useframe_by_index`

`UseFrame` with a number switches to that frame.

- Review item: none (not among the 22 review items)
- Branch: https://github.com/samir-mahendra/qweb/tree/useframe_by_index
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...useframe_by_index
- Needs: nothing

## What

`UseFrame  2` switches to the second `iframe` or `frame` element of the current document, counted from 1
as the keyword's documentation says. A number with no frame at that position raises
`NoSuchFrameException` with the number of frames on the page.

The code change is 9 lines in `QWeb/keywords/frame.py`.

## Why

The script that looks the frame up has no `return`:

```python
webelement = javascript.execute_javascript(
    'document.querySelectorAll("iframe, frame")[{}]'.format(index)
)
```

So `webelement` is always `None`, and `driver.switch_to.frame(None)` switches to the top document.
`UseFrame` with any number passes, including a number that no frame has, and the test stays on the page
itself. The keywords that follow then fail to find what is inside the frame, or find something else on
the page.

No test in `test/acceptance` calls `UseFrame` with a number, which is how this stayed unseen.

## What does not change

- `UseFrame` with an xpath.
- The frames counted are those of the current document's light DOM, as the script already asked for.
  Frames inside shadow roots are not counted.

## What does change, besides the fix

- A test that calls `UseFrame <number>` today and passes is running on the top document. With this
  change it runs inside the frame, or fails with `NoSuchFrameException` when the number has no frame.
  Either way the result of such a test can change.

## Reproduce

`test/resources/useframe_index.html` has two frames. `test/acceptance/parallel/useframe_index.robot`
switches by number and asks the current document which one it is.

| | `useframe_index.robot` |
|---|---|
| `master` (46c0e47) | 1 of 5 pass |
| This branch | 5 of 5 pass |

On `master` the two switches end on the top document (`top != first`, `top != second`), and the two
numbers with no frame raise nothing. The xpath test passes.

```
cd test && python -m robot -v BROWSER:chrome -s useframe_index acceptance
```

## Tests

- Unit: `test/unit/test_use_frame_index.py`, 6 new tests. The unit suite is 142 of 142.
- Acceptance: `useframe_index.robot`, 5 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 516 of 516. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
