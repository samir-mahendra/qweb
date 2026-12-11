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
"""InputHandler.write: the script clear announces itself with an input event."""

from unittest.mock import MagicMock, patch

from QWeb.internal import input_handler
from QWeb.internal.input_handler import InputHandler


def _scripts_of_write(*, editable=False, **kwargs):
    element = MagicMock()
    scripts = []
    with (
        patch.object(
            input_handler.javascript,
            "execute_javascript",
            side_effect=lambda script, *args: scripts.append(script),
        ),
        patch.object(InputHandler, "is_editable_text_element", return_value=editable),
    ):
        InputHandler().write(element, "new", check=True, **kwargs)
    return element, scripts


def test_the_value_clear_sends_an_input_event():
    element, scripts = _scripts_of_write()
    assert scripts[0].startswith('arguments[0].value = ""; ')
    assert "dispatchEvent(new InputEvent('input'" in scripts[0]
    element.send_keys.assert_called_with("new")


def test_the_event_bubbles_and_leaves_a_shadow_tree():
    _, scripts = _scripts_of_write()
    assert "{bubbles: true, composed: true}" in scripts[0]


def test_the_clear_of_an_editable_element_sends_it_too():
    _, scripts = _scripts_of_write(editable=True)
    assert len(scripts) == 1
    assert scripts[0].startswith('arguments[0].innerText=""; ')
    assert "dispatchEvent(new InputEvent('input'" in scripts[0]


def test_the_clear_sends_no_focus_blur_or_change():
    _, scripts = _scripts_of_write()
    for word in ("focus", "blur", "'change'"):
        assert word not in scripts[0]


def test_with_a_clear_key_no_script_runs():
    element, scripts = _scripts_of_write(clear_key="{CONTROL + A}")
    assert not scripts
    assert element.send_keys.call_count == 2  # the clear keys, then the text
