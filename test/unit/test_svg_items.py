# -*- coding: utf-8 -*-
"""SVG elements in the item search and in the script click.

- get_item_elements_from_shadow_dom.js compares tag names in upper case. The tag
  name of an SVG element is lower case ("svg", "path"), so it never matched.
- actions.js_click calls click() only where the element has it. An SVG element
  does not, and gets the click event.
"""
import json
import shutil
import subprocess
from unittest.mock import patch

import pytest

from QWeb.internal import actions, javascript

NODE = shutil.which("node")

_WALK = r"""
const nodes = [{ tagName: "DIV" }, { tagName: "svg" }, { tagName: "path" }, { tagName: "BUTTON" }, {}];
globalThis.document = { body: {} };
function recursiveWalk(root, visit) { nodes.forEach(visit); }
function items(tag) {
  const f = new Function("recursiveWalk", "return (function () {" + SRC + "}).apply(null, arguments[1]);");
  return f(recursiveWalk, [tag]).map(function (n) { return n.tagName; });
}
console.log(JSON.stringify({ all: items(null), svg: items("svg"), path: items("path"),
                             button: items("button") }));
"""


@pytest.fixture(scope="module")
def items(tmp_path_factory):
    if NODE is None:
        pytest.skip("node is not installed")
    runner = tmp_path_factory.mktemp("svg_items") / "run.js"
    runner.write_text(
        "const SRC = " + json.dumps(javascript.load_js("get_item_elements_from_shadow_dom.js"))
        + ";\n" + _WALK, encoding="utf-8")
    proc = subprocess.run([NODE, str(runner)], capture_output=True, text=True, check=False,
                          timeout=60)
    assert proc.returncode == 0, f"node failed: {proc.stderr}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


def test_an_svg_is_among_the_default_items(items):
    assert "svg" in items["all"]
    assert "DIV" in items["all"] and "BUTTON" in items["all"]


def test_a_shape_is_among_the_default_items(items):
    assert "path" in items["all"]


def test_a_given_svg_tag_matches(items):
    assert items["svg"] == ["svg"]
    assert items["path"] == ["path"]


def test_a_given_html_tag_matches_as_before(items):
    assert items["button"] == ["BUTTON"]


def test_the_script_click_does_not_need_a_click_method():
    with patch.object(actions.javascript, "execute_javascript") as run:
        actions.js_click("element")
    script, element = run.call_args[0]
    assert element == "element"
    assert "typeof el.click === 'function'" in script
    assert "dispatchEvent" in script and "MouseEvent('click'" in script


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_the_script_click_on_both_kinds_of_element(tmp_path):
    with patch.object(actions.javascript, "execute_javascript") as run:
        actions.js_click("element")
    script = run.call_args[0][0]
    runner = tmp_path / "click.js"
    runner.write_text(
        "const SRC = " + json.dumps(script) + ";\n" + r"""
globalThis.window = {};
globalThis.MouseEvent = function (type, init) { this.type = type; this.bubbles = init.bubbles; };
const html = { clicked: 0, click: function () { this.clicked++; } };
const svg = { events: [], dispatchEvent: function (e) { this.events.push([e.type, e.bubbles]); } };
new Function(SRC).call(null, html);
new Function(SRC).call(null, svg);
console.log(JSON.stringify({ html: html.clicked, svg: svg.events }));
""", encoding="utf-8")
    proc = subprocess.run([NODE, str(runner)], capture_output=True, text=True, check=False,
                          timeout=60)
    assert proc.returncode == 0, f"node failed: {proc.stderr}"
    assert json.loads(proc.stdout.strip().splitlines()[-1]) == {"html": 1, "svg": [["click", True]]}
