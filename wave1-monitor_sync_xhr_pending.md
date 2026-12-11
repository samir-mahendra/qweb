# `monitor_sync_xhr_pending`

A synchronous XMLHttpRequest is not counted as pending.

- Review item: 4
- Branch: https://github.com/samir-mahendra/qweb/tree/monitor_sync_xhr_pending
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...monitor_sync_xhr_pending
- Needs: nothing

## What

The request monitor (`QWeb/internal/js/install_monitor.js`) no longer counts a synchronous
`XMLHttpRequest`, one opened with `open(method, url, false)`.

The change is four lines in one file: `open` notes whether the request is synchronous, and `send` skips
the count when it is.

## Why

The monitor counts a request after the page's own `send()` has returned:

```js
XMLHttpRequest.prototype.send = function() {
    const returnVal = _send.apply(this, arguments);
    ...
    this.__xhrSent = true;
    window.__xhrMon.pending++;
```

A synchronous request has ended by then. Its `loadend` fired inside `_send`, before `__xhrSent` was set,
so `done()` returned without doing anything. Nothing ever takes the count back, and `pending` stays at 1
for as long as the document lives.

From then on the `enhanced` wait never sees the network idle. Every keyword waits out `XHRTimeout` and
goes on with "Page was not ready after N seconds". Nothing fails. The test is only slow, by `XHRTimeout`
on every keyword.

Pages that still send synchronous requests are not rare in older enterprise applications. ServiceNow's
classic interface is one: it loads some of its scripts that way. On such a page the only cure today is
`SetConfig  XHRTimeout  none`, which switches the network check off altogether.

## What does not change

- An asynchronous request is counted from `send()` until it ends, as before.
- A request whose body says `"connectionType":"long-polling"` is not counted, as before.
- `fetch` is counted as before.
- An `XMLHttpRequest` object that is opened synchronously and later opened again asynchronously is
  counted on the second use.

## Reproduce

`test/resources/sync_xhr.html` has two buttons. One sends a synchronous request, the other an
asynchronous one. Both go to a `data:` URL, so the page needs no server.

`test/acceptance/parallel/sync_xhr.robot` clicks a button, runs two `VerifyText` keywords, and checks
that they took under 3 seconds and that the monitor's `pending` is 0. It sets `XHRTimeout` to 10.

| | `sync_xhr.robot` |
|---|---|
| `master` (46c0e47) | 1 of 2 pass |
| This branch | 2 of 2 pass |

On `master` the synchronous case fails with "two keywords after the request took 20.14s": each of the
two keywords waited the full 10 seconds.

## Tests

- Unit: `test/unit/test_install_monitor_js.py`, 7 new tests. They run the monitor script under node
  against a stub `window` and skip when node is not installed. On `master` the test for the synchronous
  request fails and the other six pass. The unit suite is 143 of 143.
- Acceptance: `sync_xhr.robot`, 2 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 513 of 513. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
