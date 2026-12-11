# -*- coding: utf-8 -*-
"""The wait after a click whose request has not started yet.

What is locked:

- install_monitor.js: pointerdown, mousedown and click (capture phase) stamp
  lastPointerTs; every counted request stamps lastReqStartTs when it starts; a
  second install adds no second listener;
- wait_status_lite.js: the DOM-quiet window starts at the last pointer action,
  and clickUnanswered is true while that action is later than the last request
  start. A pointer action marked as a focus click (focusClickTs) does neither;
- actions.write: the click that focuses the field (ClickToFocus, click=True) is
  marked as a focus click;
- xhr.wait_xhr: with clickUnanswered at the start of its DOM-quiet phase, a
  request that starts during that phase sends the wait back to the network
  check. With no click waiting for a request, or with the network check
  skipped (XHRTimeout none), the phase is as it was.

The scripts run under node against a stub window (skipped when node is not
installed).
"""
import json
import shutil
import subprocess
from unittest.mock import patch

import pytest

from selenium.common.exceptions import WebDriverException

from QWeb.internal import actions, javascript, xhr

NODE = shutil.which("node")

IDLE_QUIET = {"ready": True, "networkIdle": True, "domQuiet": True, "pending": 0}
IDLE_BUSY_DOM = {"ready": True, "networkIdle": True, "domQuiet": False, "pending": 0}
CLICKED_BUSY_DOM = dict(IDLE_BUSY_DOM, clickUnanswered=True)
REQUEST = {"ready": True, "networkIdle": False, "domQuiet": False, "pending": 1}

# The click's own redraw keeps the DOM busy, its request starts during the DOM-quiet
# phase and runs for five probes, then the page draws.
PAGE = [CLICKED_BUSY_DOM, CLICKED_BUSY_DOM] + [REQUEST] * 5 + [IDLE_BUSY_DOM, IDLE_QUIET]
# The same series with no click waiting for its request: a page load, or a click the
# page has already answered. The request is background work.
BACKGROUND = [IDLE_BUSY_DOM, IDLE_BUSY_DOM] + [REQUEST] * 5 + [IDLE_BUSY_DOM, IDLE_QUIET]


def _run_wait(statuses, skip_network=False):
    """wait_xhr over a scripted series of statuses (the last one repeats).

    The clock moves 100 ms per probe, so the DOM-quiet cap (RenderWait 200 ms x 1.5)
    runs out after three probes in that phase."""
    feed = iter(statuses)
    last = statuses[-1]
    seen = []
    clock = [1000.0]

    def status(quiet_ms=400):  # pylint: disable=unused-argument
        clock[0] += 0.1
        s = next(feed, last)
        seen.append(s)
        return s

    with patch.object(xhr, "setup_xhr_monitor"), \
            patch.object(xhr, "_parse_spinner_selectors", return_value=None), \
            patch.object(xhr, "get_light_status", side_effect=status), \
            patch.object(xhr.config, "get_config", return_value="200ms"), \
            patch.object(xhr.time, "time", side_effect=lambda: clock[0]), \
            patch.object(xhr.time, "sleep"):
        xhr.wait_xhr(timeout=30, poll_interval=0.001, skip_network=skip_network)
    return seen


def test_a_request_that_starts_after_the_click_is_waited_for():
    assert _run_wait(PAGE) == PAGE  # through the request, to the quiet page


def test_a_request_with_no_click_waiting_for_it_is_left_to_the_cap():
    seen = _run_wait(BACKGROUND)
    assert seen[-1] == REQUEST  # the cap ran out with the request in flight, as before
    assert len(seen) < len(BACKGROUND)


def test_xhr_timeout_none_does_not_go_back_to_the_network():
    seen = _run_wait(PAGE, skip_network=True)
    assert seen[-1] == REQUEST
    assert len(seen) < len(PAGE)


def test_a_quiet_page_returns_at_once():
    assert _run_wait([dict(IDLE_QUIET, clickUnanswered=True)]) == [
        dict(IDLE_QUIET, clickUnanswered=True)]


def test_a_click_that_asks_for_nothing_costs_the_quiet_window_only():
    series = [CLICKED_BUSY_DOM, CLICKED_BUSY_DOM, dict(IDLE_QUIET, clickUnanswered=True)]
    assert _run_wait(series) == series


def _node(tmp_path, name, prelude, body):
    if NODE is None:
        pytest.skip("node is not installed")
    runner = tmp_path / name
    runner.write_text(prelude + body, encoding="utf-8")
    proc = subprocess.run([NODE, str(runner)], capture_output=True, text=True, check=False,
                          timeout=60)
    assert proc.returncode == 0, f"node failed: {proc.stderr}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


_MONITOR = r"""
const listeners = {};
class FakeXHR {
  constructor() { this._l = {}; this._rs = 0; }
  open() { this._rs = 1; }
  send() { this._rs = 2; }
  addEventListener(t, fn) { (this._l[t] = this._l[t] || []).push(fn); }
  finish() {
    this._rs = 4;
    (this._l["loadend"] || []).forEach((f) => f.call(this));
  }
}
Object.defineProperty(FakeXHR.prototype, "readyState",
  { get() { return this._rs; }, configurable: true });
let resolveFetch = null;
const window = {
  XMLHttpRequest: FakeXHR,
  fetch: function () { return new Promise(function (r) { resolveFetch = r; }); },
  addEventListener: function (t, fn, capture) {
    (listeners[t] = listeners[t] || []).push({ fn: fn, capture: capture });
  },
};
globalThis.window = window;
globalThis.XMLHttpRequest = FakeXHR;
const install = new Function(INSTALL_SRC);
const mon = () => window.__xhrMon;

(async () => {
  const out = {};
  install.call(null);
  out.fresh = { pending: mon().pending, requestStart: mon().lastReqStartTs || 0,
                pointer: mon().lastPointerTs || 0 };

  const a = new window.XMLHttpRequest();
  a.open("GET", "/a", true);
  a.send();
  out.xhrSent = { pending: mon().pending, stamped: mon().lastReqStartTs > 0 };
  mon().lastReqStartTs = 0;
  a.finish();
  out.xhrDone = { pending: mon().pending, stamped: mon().lastReqStartTs > 0 };

  const p = window.fetch("/b");
  out.fetchSent = { pending: mon().pending, stamped: mon().lastReqStartTs > 0 };
  mon().lastReqStartTs = 0;
  resolveFetch({});
  await p;
  await new Promise((r) => setTimeout(r, 0));
  out.fetchDone = { pending: mon().pending, stamped: mon().lastReqStartTs > 0 };

  out.listeners = Object.keys(listeners).sort();
  out.capture = out.listeners.every((t) => listeners[t].every((x) => x.capture === true));
  out.stamps = {};
  for (const t of out.listeners) {
    mon().lastMutationTs = 0; mon().lastPointerTs = 0;
    listeners[t][0].fn({ type: t });
    out.stamps[t] = mon().lastPointerTs > 0 && mon().lastMutationTs === 0;
  }

  install.call(null);
  out.afterSecondInstall = out.listeners.map((t) => listeners[t].length);
  console.log(JSON.stringify(out));
})();
"""


@pytest.fixture(scope="module")
def monitor(tmp_path_factory):
    src = javascript.load_js("install_monitor.js")
    return _node(tmp_path_factory.mktemp("monitor"), "monitor.js",
                 "const INSTALL_SRC = " + json.dumps(src) + ";\n", _MONITOR)


def test_a_fresh_monitor_has_no_stamps(monitor):
    assert monitor["fresh"] == {"pending": 0, "requestStart": 0, "pointer": 0}


def test_an_xhr_stamps_its_start_and_not_its_end(monitor):
    assert monitor["xhrSent"] == {"pending": 1, "stamped": True}
    assert monitor["xhrDone"] == {"pending": 0, "stamped": False}


def test_a_fetch_stamps_its_start_and_not_its_end(monitor):
    assert monitor["fetchSent"] == {"pending": 1, "stamped": True}
    assert monitor["fetchDone"] == {"pending": 0, "stamped": False}


def test_only_pointer_actions_are_listened_to_in_the_capture_phase(monitor):
    assert monitor["listeners"] == ["click", "mousedown", "pointerdown"]
    assert monitor["capture"] is True


def test_a_pointer_action_is_stamped_and_is_no_mutation(monitor):
    assert monitor["stamps"] == {"click": True, "mousedown": True, "pointerdown": True}


def test_a_second_install_adds_no_second_listener(monitor):
    assert monitor["afterSecondInstall"] == [1, 1, 1]


_STATUS = r"""
globalThis.document = { readyState: "complete" };
globalThis.window = {};
const status = new Function(STATUS_SRC);
const out = {};
out.noMonitor = status.call(null, 200).clickUnanswered;
window.__xhrMon = { pending: 0, lastMutationTs: 1 };
out.noClick = status.call(null, 200).clickUnanswered;
window.__xhrMon.lastReqStartTs = 100; window.__xhrMon.lastPointerTs = 200;
out.clickAfterRequest = status.call(null, 200).clickUnanswered;
window.__xhrMon.lastReqStartTs = 300;
out.requestAfterClick = status.call(null, 200).clickUnanswered;
delete window.__xhrMon.lastReqStartTs;
out.clickAndNoRequestEver = status.call(null, 200).clickUnanswered;

// The DOM-quiet window: the last mutation is long ago, the click is now.
const pick = (s) => ({ domQuiet: s.domQuiet, clickUnanswered: s.clickUnanswered });
window.__xhrMon = { pending: 0, lastMutationTs: -100000 };
out.quietPage = pick(status.call(null, 200));
window.__xhrMon.lastPointerTs = performance.now();
out.afterClick = pick(status.call(null, 200));
window.__xhrMon.focusClickTs = window.__xhrMon.lastPointerTs;
out.afterFocusClick = pick(status.call(null, 200));
window.__xhrMon.lastPointerTs = performance.now() + 1;
out.afterTheNextClick = pick(status.call(null, 200));
window.__xhrMon.focusClickTs = window.__xhrMon.lastPointerTs;
window.__xhrMon.lastMutationTs = performance.now();
out.focusClickThatChangedThePage = pick(status.call(null, 200));
console.log(JSON.stringify(out));
"""


def test_the_status_reports_a_click_no_request_has_followed(tmp_path):
    got = _node(tmp_path, "status.js",
                "const STATUS_SRC = " + json.dumps(javascript.load_js("wait_status_lite.js")) + ";\n",
                _STATUS)
    assert {k: got[k] for k in ("noMonitor", "noClick", "clickAfterRequest", "requestAfterClick",
                                "clickAndNoRequestEver")} == {
        "noMonitor": False, "noClick": False, "clickAfterRequest": True,
        "requestAfterClick": False, "clickAndNoRequestEver": True}


@pytest.fixture(scope="module")
def window_status(tmp_path_factory):
    return _node(tmp_path_factory.mktemp("status"), "status.js",
                 "const STATUS_SRC = " + json.dumps(javascript.load_js("wait_status_lite.js")) + ";\n",
                 _STATUS)


def test_a_click_starts_the_quiet_window(window_status):
    assert window_status["quietPage"] == {"domQuiet": True, "clickUnanswered": False}
    assert window_status["afterClick"] == {"domQuiet": False, "clickUnanswered": True}


def test_a_focus_click_starts_no_window_and_the_next_click_does(window_status):
    assert window_status["afterFocusClick"] == {"domQuiet": True, "clickUnanswered": False}
    assert window_status["afterTheNextClick"] == {"domQuiet": False, "clickUnanswered": True}


def test_a_focus_click_that_changed_the_page_is_still_waited_for(window_status):
    assert window_status["focusClickThatChangedThePage"] == {"domQuiet": False,
                                                             "clickUnanswered": False}


def _write(click):
    calls = []
    with patch.object(actions, "wd_click", side_effect=lambda el: calls.append("click")), \
            patch.object(actions.xhr, "focus_click_is_no_action",
                         side_effect=lambda: calls.append("mark")), \
            patch.object(actions.input_handler, "write",
                         side_effect=lambda *a, **k: calls.append("type")):
        actions.write.__wrapped__("element", "text", timeout=1, click=click)
    return calls


def test_the_focus_click_of_a_typing_keyword_is_marked_before_it_types():
    assert _write(True)[:3] == ["click", "mark", "type"]


def test_typing_without_the_focus_click_marks_nothing():
    assert _write(False)[:1] == ["type"]


def test_marking_runs_one_script_and_a_driver_error_does_not_fail_the_keyword():
    with patch.object(xhr.javascript, "execute_javascript") as run:
        xhr.focus_click_is_no_action()
    run.assert_called_once_with(xhr.JS_FOCUS_CLICK)
    with patch.object(xhr.javascript, "execute_javascript",
                      side_effect=WebDriverException("no window")):
        xhr.focus_click_is_no_action()
