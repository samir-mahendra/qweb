# -*- coding: utf-8 -*-
# --------------------------
# Copyright © 2014 -            Qentinel Group.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ---------------------------
"""InputHandler.write on an input of type range.

A slider has no text. The script clear sets it to its middle and send_keys
of digits does nothing, so the value is set through the element and sent
with the input and change events of a drag. Nothing is cleared or typed and
no line break follows. Every other input keeps the old flow.
The browser side is in test/acceptance/parallel/range_input.robot.
"""

from unittest.mock import MagicMock, patch

import pytest

from QWeb.internal import input_handler
from QWeb.internal.exceptions import QWebValueError
from QWeb.internal.input_handler import InputHandler


def _write(text, *, is_range=True, landed=None, line_break_key=""):
    element = MagicMock()
    scripts = []

    def run_js(script, *args):
        scripts.append((script, args))
        if script == InputHandler._IS_RANGE_JS:
            return is_range
        if script == InputHandler._SET_RANGE_JS:
            return args[1] if landed is None else landed
        return None

    with (
        patch.object(input_handler.javascript, "execute_javascript", side_effect=run_js),
        patch.object(InputHandler, "is_editable_text_element", return_value=False),
        patch.object(input_handler.logger, "warn") as warn,
    ):
        InputHandler(line_break_key=line_break_key).write(element, text)
    return element, scripts, warn


def _ran(scripts, script):
    return [args for s, args in scripts if s == script]


def test_a_range_is_set_once_through_its_value_and_nothing_is_typed():
    element, scripts, warn = _write("39")
    assert _ran(scripts, InputHandler._SET_RANGE_JS) == [(element, "39")]
    assert not any('value = ""' in s for s, _ in scripts)  # no script clear
    element.send_keys.assert_not_called()  # neither the text nor the line break key
    warn.assert_not_called()


def test_the_range_check_runs_before_any_other_script():
    _, scripts, _ = _write("39")
    assert scripts[0][0] == InputHandler._IS_RANGE_JS


def test_the_value_is_sent_with_input_and_change():
    script = InputHandler._SET_RANGE_JS
    assert script.index("new Event('input'") < script.index("new Event('change'")
    assert script.count("{bubbles: true, composed: true}") == 2


def test_a_number_with_spaces_or_a_fraction_is_taken():
    element, scripts, _ = _write(" 2.5 ")
    assert _ran(scripts, InputHandler._SET_RANGE_JS) == [(element, "2.5")]


def test_a_range_rejects_a_value_that_is_not_a_number():
    with pytest.raises(QWebValueError, match="range input takes a number"):
        _write("abc")


def test_a_value_the_element_moved_is_warned_about_not_raised():
    _, _, warn = _write("150", landed="100")
    assert "'100'" in warn.call_args.args[0]
    assert "'150'" in warn.call_args.args[0]


def test_an_input_that_is_not_a_range_keeps_the_old_flow():
    element, scripts, _ = _write("hello", is_range=False)
    assert not _ran(scripts, InputHandler._SET_RANGE_JS)
    assert any('value = ""' in s for s, _ in scripts)  # the script clear, as before
    element.send_keys.assert_any_call("hello")
    element.send_keys.assert_any_call("")
