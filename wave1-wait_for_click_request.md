# `wait_for_click_request`

The wait after a click waits for the request that the click asked for, when that request starts a moment
after the click.

- Review item: 4
- Branch: https://github.com/samir-mahendra/qweb/tree/wait_for_click_request
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...wait_for_click_request
- Needs: nothing. It merges cleanly with `monitor_sync_xhr_pending` and `monitor_at_document_start`.

## What

Three small changes to the `enhanced` wait:

- **`install_monitor.js`:**
  - `pointerdown`, `mousedown` and `click` (capture phase, on `window`) stamp `lastMutationTs`, so the
    DOM-quiet window starts at the click. They also stamp a new `lastPointerTs`.
  - Every counted request stamps a new `lastReqStartTs` when it starts.
- **`wait_status_lite.js`:** the status has one more field, `clickUnanswered`. It is true while the last
  pointer action is later than the last request start.
- **`xhr.wait_xhr`:** if `clickUnanswered` is true when the DOM-quiet step begins, each poll of that step
  looks at the network first. If a request has started, the wait goes back to the network check and
  runs its steps again from there.

The code change is 40 lines in three files.

## Why

`wait_xhr` checks the network once and then waits for DOM quiet, for at most 1.5 times `RenderWait`
(300 ms by default). During that step it does not look at the network again.

Some pages send a click's request a moment after the click, not inside the click handler. A menu closes
first, or the framework batches the call. On such a page:

1. The keyword clicks and returns.
2. The next keyword's wait finds nothing pending, because the request has not started.
3. The DOM-quiet step ends on its own clock, with the request now in flight.
4. The keyword runs on the view that is about to be replaced.

The case I met is the list view of ServiceNow's Agent Workspace. The list request starts 115 to 140 ms
after the click on a menu entry, while the menu is still closing. The next `ClickText` then clicked a
button of the old list. It showed on a browser that had just started, where the page is slower. With the
three branches of this wave together, the keyword met the new list 6 times out of 6 on such a browser.

The click stamp is needed for the same case when the click changes nothing in the DOM at once. Then the
page was already quiet, the wait returned at its first check, and the DOM-quiet step never ran.

## What does not change

- **No click waiting for a request:** the DOM-quiet step is as it was. This covers a page load, typing,
  and a click that a request has already followed. A background request that starts during the step is
  left to the cap, as today. I narrowed the rule to this on purpose: when the step went back for any
  request, the first keyword on a Salesforce Lightning page waited for the header's background requests,
  which start up to 4 seconds after the page is drawn.
- **`XHRTimeout none`:** the step does not look at the network.
- **Keys stamp nothing.** A quiet window after every keystroke made each typing step about 0.6 seconds
  slower in my runs, and closed no case.
- **A click inside a frame** is not seen by the monitor of the top document. Nothing changes there.
- `RenderWait`, the cap and the order of the steps are unchanged. There is no new setting.

## What does change, besides the fix

- **A keyword right after a click waits until `RenderWait` has passed since the click,** even when the
  click changed nothing. In the test below this is 0.6 s against 0.3 s for a click and a verify. Over
  whole suites on Salesforce and ServiceNow I measured about 0.13 seconds per step.
- **The limit:** a request that starts later than the DOM-quiet step runs (about 200 to 300 ms after
  the click by default) is not waited for. `RenderWait` moves that limit.

## Reproduce

`test/resources/xhr_click/` is a small Flask app, like the one behind `serial/xhr.robot`. Its page has
two lists, each with a "New" button. "Open list B" closes its menu at once, asks for the list 150 ms
later, and draws list B when the answer arrives a second after that.

`test/acceptance/serial/xhr_click.robot` clicks "Open list B", then "New", and checks that "New" was the
one of list B. A second test checks that a click which asks for nothing, followed by a verify, takes
under 1.5 seconds.

| | `xhr_click.robot` |
|---|---|
| `master` (46c0e47) | 1 of 2 pass |
| This branch | 2 of 2 pass |

On `master` the first test fails with `Unable to find element for locator New opened from List B`: the
second click landed on list A's button.

The suite carries the `FLASK` tag, so it runs where `serial/xhr.robot` runs.

```
cd test && python -m robot -v BROWSER:chrome -s xhr_click acceptance
```

## Tests

- Unit: `test/unit/test_wait_click_request.py`, 12 new tests. Five run `wait_xhr` over a scripted
  series of statuses. Seven run the two scripts under node against a stub `window` (skipped when node is
  not installed). On `master` 7 of the 12 fail and the 5 that describe unchanged behaviour pass. The unit
  suite is 148 of 148.
- Acceptance: `xhr_click.robot`, 2 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 511 of 511. On `master`: 511 of 511. The count is that of `master`, because `xhr_click.robot` carries the `FLASK` tag, which the macOS job leaves out. I ran it on its own: 2 of 2.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
