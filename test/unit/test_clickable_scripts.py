# -*- coding: utf-8 -*-
"""get_clickable.js and get_clickable_from_shadow_dom.js, run under node against stub nodes.

What is locked:

- an element with no innerText (an SVG element with href) is skipped by the light
  DOM script, which used to throw on it and return nothing for the whole page;
- an input is matched by its value in the shadow DOM script, which used to throw
  on every input.
"""
import json
import shutil
import subprocess

import pytest

from QWeb.internal import javascript

NODE = shutil.which("node")

_NODES = r"""
function el(tag, text, attrs, value) {
  return { tagName: tag, innerText: text, value: value,
           getAttribute: function (n) { return (attrs || {})[n] == null ? null : attrs[n]; } };
}
const nodes = [
  el("use", undefined, { href: "#dot" }),
  el("BUTTON", "Save", { type: "button" }),
  el("INPUT", undefined, { type: "submit" }, "Send"),
  el("A", " Save all ", { href: "/all" }),
];
globalThis.document = { body: {}, querySelectorAll: function () { return nodes; } };
function recursiveWalk(root, visit) { nodes.forEach(visit); }
function call(src) {
  const rest = Array.prototype.slice.call(arguments, 1);
  const f = new Function("recursiveWalk", "return (function () {" + src + "}).apply(null, arguments[1]);");
  try {
    return f(recursiveWalk, rest).map(function (n) { return n.tagName; });
  } catch (e) {
    return ["threw " + e.name];
  }
}
const out = {
  lightSave: call(LIGHT, "Save"),
  lightSend: call(LIGHT, "Send"),
  shadowSave: call(SHADOW, "Save", false),
  shadowSavePartial: call(SHADOW, "Save", true),
  shadowSend: call(SHADOW, "Send", false),
};
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def found(tmp_path_factory):
    if NODE is None:
        pytest.skip("node is not installed")
    runner = tmp_path_factory.mktemp("clickable") / "run.js"
    runner.write_text(
        "const LIGHT = " + json.dumps(javascript.load_js("get_clickable.js")) + ";\n"
        + "const SHADOW = " + json.dumps(javascript.load_js("get_clickable_from_shadow_dom.js"))
        + ";\n" + _NODES, encoding="utf-8")
    proc = subprocess.run([NODE, str(runner)], capture_output=True, text=True, check=False,
                          timeout=60)
    assert proc.returncode == 0, f"node failed: {proc.stderr}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


def test_the_light_script_skips_an_element_with_no_text(found):
    assert found["lightSave"] == ["BUTTON"]


def test_the_light_script_matches_an_input_by_its_value(found):
    assert found["lightSend"] == ["INPUT"]


def test_the_shadow_script_matches_an_input_by_its_value(found):
    assert found["shadowSend"] == ["INPUT"]


def test_the_shadow_script_matches_text_as_before(found):
    assert found["shadowSave"] == ["BUTTON"]
    assert found["shadowSavePartial"] == ["BUTTON", "A"]
