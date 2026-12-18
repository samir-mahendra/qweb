# -*- coding: utf-8 -*-
"""install_monitor.js and the first wait on a document, run under node.

A monitor installed by a wait has not seen the requests of the load, so the
install writes the click mark (`watchUntil`) and the click rule watches that
first wait. What is locked:

- a fresh install writes the mark, at the time of the install;
- a click mark written before the install is kept;
- a second install does not move the mark.
"""
import json
import shutil
import subprocess

import pytest

from QWeb.internal import javascript

NODE = shutil.which("node")

_RUN = r"""
function freshWindow() {
  const w = {};
  globalThis.window = w;
  return w;
}
const install = new Function(INSTALL_SRC);
const out = {};

let w = freshWindow();
const before = performance.now();
install.call(null);
const after = performance.now();
out.freshIsNumber = typeof w.__xhrMon.watchUntil === "number";
out.freshIsNow = w.__xhrMon.watchUntil >= before && w.__xhrMon.watchUntil <= after;

w = freshWindow();
w.__xhrMon = { watchUntil: 12.5 };               // mark_click.js ran before any wait
install.call(null);
out.clickMarkKept = w.__xhrMon.watchUntil;
out.installedAfterMark = w.__xhrMon.installed;

w = freshWindow();
install.call(null);
const first = w.__xhrMon.watchUntil;
install.call(null);
out.secondInstallSame = w.__xhrMon.watchUntil === first;
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def states(tmp_path_factory):
    if NODE is None:
        pytest.skip("node is not installed")
    src = javascript.load_js("install_monitor.js")
    runner = tmp_path_factory.mktemp("install_first_wait") / "run.js"
    runner.write_text("const INSTALL_SRC = " + json.dumps(src) + ";\n" + _RUN, encoding="utf-8")
    proc = subprocess.run(
        [NODE, str(runner)], capture_output=True, text=True, check=False, timeout=60
    )
    assert proc.returncode == 0, f"node failed: {proc.stderr}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


def test_a_fresh_install_writes_the_mark_at_install_time(states):
    assert states["freshIsNumber"] is True
    assert states["freshIsNow"] is True


def test_a_click_mark_from_before_the_install_is_kept(states):
    assert states["clickMarkKept"] == 12.5
    assert states["installedAfterMark"] is True


def test_a_second_install_does_not_move_the_mark(states):
    assert states["secondInstallSame"] is True
