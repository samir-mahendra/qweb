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
"""InputHandler.write: the second clear, after the focus step.

A field whose component writes its old value back on focus is cleared again.
With text to type, that clear sends input only and the text goes to the
focused field by keyboard actions. So does the text of a focused field that the
driver would blur and focus again, whether its value came back or not. Typing
an empty value, or a field that does not have the focus, keeps the change event
and send_keys.
The browser side is in test/acceptance/parallel/change_model_input.robot.
"""

from unittest.mock import MagicMock, patch

import pytest
from selenium.common.exceptions import ElementNotInteractableException
from selenium.webdriver.common.keys import Keys

from QWeb.internal import input_handler
from QWeb.internal.input_handler import InputHandler


def _write(
    text,
    *,
    restored=True,
    focused=True,
    refocused=False,
    document_focused=True,
    focus_step=None,
    **kwargs,
):
    element = MagicMock()
    if focus_step is not None:
        element.send_keys.side_effect = [focus_step, None]
    calls = []

    def run_js(script, *args):
        calls.append((script, args))
        if script == InputHandler._HAS_FOCUS_JS:
            return focused
        if script == InputHandler._RECLEAR_JS:
            return restored
        if script == InputHandler._DRIVER_REFOCUSES_JS:
            return refocused
        if "hasFocus" in script:
            return document_focused
        return None

    with (
        patch.object(input_handler.javascript, "execute_javascript", side_effect=run_js),
        patch.object(input_handler, "ActionChains") as chains,
        patch.object(InputHandler, "is_editable_text_element", return_value=False),
    ):
        InputHandler(**kwargs).write(element, text, check=True)
    reclear = [args for script, args in calls if script == InputHandler._RECLEAR_JS]
    return element, chains, reclear


def test_a_restored_field_with_text_is_typed_by_actions_without_change():
    element, chains, reclear = _write("13 Dec 2025")
    assert reclear == [(element, False)]
    chains.assert_called_once_with(element.parent)
    chains.return_value.send_keys.assert_called_once_with("13 Dec 2025")
    assert element.send_keys.call_args_list[-1].args == ("",)  # only the focus step


def test_an_empty_value_keeps_the_change_and_types_nothing_by_actions():
    element, chains, reclear = _write("")
    assert reclear == [(element, True)]
    chains.assert_not_called()


def test_a_field_without_the_focus_keeps_the_change_and_send_keys():
    element, chains, reclear = _write("13 Dec 2025", focused=False)
    assert reclear == [(element, True)]
    chains.assert_not_called()
    element.send_keys.assert_called_with("13 Dec 2025")


@pytest.mark.parametrize("focused", [True, False])
def test_a_field_that_kept_the_clear_is_typed_by_send_keys(focused):
    element, chains, _ = _write("13 Dec 2025", restored=False, focused=focused)
    chains.assert_not_called()
    element.send_keys.assert_called_with("13 Dec 2025")


def test_a_field_the_driver_would_refocus_is_typed_by_actions_though_it_kept_the_clear():
    element, chains, reclear = _write("13 Dec 2025", restored=False, refocused=True)
    assert reclear == [(element, False)]
    chains.return_value.send_keys.assert_called_once_with("13 Dec 2025")
    assert element.send_keys.call_args_list[-1].args == ("",)  # only the focus step


def test_a_field_the_driver_would_refocus_keeps_send_keys_without_the_focus():
    element, chains, reclear = _write("13 Dec 2025", restored=False, focused=False, refocused=True)
    assert reclear == [(element, True)]
    chains.assert_not_called()
    element.send_keys.assert_called_with("13 Dec 2025")


def test_the_focus_step_types_nothing_into_a_focused_document():
    element, _, _ = _write("13 Dec 2025", restored=False)
    assert element.send_keys.call_args_list[0].args == ("",)


def test_the_focus_step_is_a_lone_shift_when_the_document_has_no_focus():
    element, _, _ = _write("13 Dec 2025", restored=False, document_focused=False)
    assert element.send_keys.call_args_list[0].args == (Keys.SHIFT,)


def test_a_field_that_refuses_the_focus_step_is_written_as_before():
    element, chains, reclear = _write("13 Dec 2025", focus_step=ElementNotInteractableException())
    assert not reclear
    chains.assert_not_called()
    element.send_keys.assert_called_with("13 Dec 2025")


def test_another_input_method_keeps_its_writer_and_the_change():
    element, chains, reclear = _write("13 Dec 2025", input_method="javascript")
    assert reclear == [(element, True)]
    chains.assert_not_called()


def test_with_a_clear_key_there_is_no_focus_step():
    element, chains, reclear = _write("13 Dec 2025", clear_key="{CONTROL + A}")
    assert not reclear
    chains.assert_not_called()
