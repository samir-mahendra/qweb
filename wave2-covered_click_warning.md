# `covered_click_warning`

When the driver refuses a click because another element covers the target, the log says so and names
the covering element.

- Review item: 14
- Branch: https://github.com/samir-mahendra/qweb/tree/covered_click_warning
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...covered_click_warning
- Needs: nothing

## What

`actions.wd_click` logs a warning when the click fails with `ElementClickInterceptedException`:

```
Click intercepted: <div id="cover" class="glass"> would receive it, not the target. Using a script click instead.
```

The element is taken from the driver's own message, cut to its opening tag. Chrome and Edge write
"Other element would receive the click: ...", Firefox writes "because another element ... obscures it". When the message names none, the warning says "another element". With
`js_click=False` the last sentence is "No click was made."

The code change is 25 lines in `QWeb/internal/actions.py`. The click behaviour is not touched.

## Why

When a click is intercepted, QWeb clicks by script. A script click has no coordinates, so it reaches the
target even when a user could not click it: under an open panel, a toast, or a dialog's backdrop.

Today the only trace is a debug line with the driver's exception. A test that passes this way looks the
same in the log as one that clicked normally. When it later fails for a reason that follows from the
covered click (the panel was still open, the page was not ready), nothing points back to that step.

With `js_click=False` it is worse: no click is made and nothing is said, so the step passes without
having done anything.

## What does not change

- Whether and how the click is made. The script click still replaces an intercepted click, and
  `js_click=False` still switches that off.
- Other click failures (not interactable, stale, out of bounds) log what they logged before.
- A click that works logs nothing new.

## What does change

- A test that passes through a script click now has a warning in its log, and so in the console
  output of the run. A suite with many covered clicks gets as many warnings.

## Reproduce

`test/resources/covered_click.html` has a "Save" button under a transparent element, and a "Plain"
button that is not covered.

`test/acceptance/parallel/covered_click.robot` collects the warnings of each test (it replaces
`robot.api.logger.warn` with a list's `append` for the length of the test) and checks them.

| | `covered_click.robot` |
|---|---|
| `master` (46c0e47) | 1 of 3 pass |
| This branch | 3 of 3 pass |

On `master` the two covered clicks give no warning, and the test of the button that is not covered
passes.

```
cd test && python -m robot -v BROWSER:chrome -s covered_click acceptance
```

## Tests

- Unit: `test/unit/test_covered_click.py`, 6 new tests. On `master` 4 of them fail. The unit suite is
  142 of 142.
- Acceptance: `covered_click.robot`, 3 new tests, as above. They read the real message of the driver, so
  they also guard the wording that the warning is cut from. 3 of 3 on Chrome 157, Firefox 140 and
  Edge 159. On Safari QWeb always clicks by script, so the driver refuses nothing there: the two tests
  of a covered click carry `PROBLEM_IN_SAFARI`.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 514 of 514. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
