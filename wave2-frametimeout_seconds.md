# `frametimeout_seconds`

The search through child frames reads `FrameTimeout` as seconds.

- Review item: 16
- Branch: https://github.com/samir-mahendra/qweb/tree/frametimeout_seconds
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...frametimeout_seconds
- Needs: nothing

## What

`frame.all_frames` converts `CONFIG["FrameTimeout"]` with `timestr_to_secs` at the two places where it
reads it (the Safari path and the other one).

The code change is 6 lines in `QWeb/internal/frame.py`.

## Why

`FrameTimeout` is stored as it was given: `"10s"` by default, or the time string passed to `SetConfig`.
The search through child frames uses it as a number:

```python
start = time.time()
timeout = CONFIG["FrameTimeout"]
while time.time() < timeout + start:
```

This works in almost every run only because `timeout_decorator` writes a float into the setting before
a decorated keyword searches. A keyword without that decorator that has to search through frames first
fails with:

```
TypeError: can only concatenate str (not "float") to str
```

`UseFrame` with an xpath is such a keyword. Right after `OpenBrowser`, or after `ResetConfig` or
`SetConfig  FrameTimeout  5s`, `UseFrame` on a frame that sits inside another frame raises the
`TypeError`. So does a search for a frame that does not exist, where the right answer is "not found".

## What does not change

- A float in the setting (what the decorator leaves) is read as the same number of seconds.
- The search itself, and how long it runs.

## Reproduce

`test/resources/frame_first.html` holds a frame that holds a second frame, so the second one is not in
the top document. `test/acceptance/parallel/frame_first.robot` runs `ResetConfig` before each test, which
puts the stored string back, and then calls `UseFrame`.

| | `frame_first.robot` |
|---|---|
| `master` (46c0e47) | 0 of 3 pass |
| This branch | 3 of 3 pass |

On `master` all three fail with the `TypeError` above.

```
cd test && python -m robot -v BROWSER:chrome -s frame_first acceptance
```

## Tests

- Unit: `test/unit/test_frame_timeout.py`, 11 new tests: each stored form (`"1s"`, `"1"`, `"300ms"`, a
  float) on both paths. On `master` 8 of them fail. The unit suite is 147 of 147.
- Acceptance: `frame_first.robot`, 3 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 514 of 514. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
