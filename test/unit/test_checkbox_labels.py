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
"""actions.checkbox_set and the labels of an input that refuses the click.

After a refused click the labels of the input are clicked, the nearest first,
until the checkbox is in the wanted state. After each click the state gets a
moment to change. An input that accepts the click is handled as before.
"""

from unittest.mock import MagicMock, patch

from selenium.common.exceptions import WebDriverException

from QWeb.internal import actions


class _Box:
    """An input that refuses its own click, with labels that turn it on or not."""

    def __init__(self, working=(), parent_tag="div"):
        self.on = False
        self.clicks = []
        self.parent = self._clickable("parent", works=False)
        self.parent.tag_name = parent_tag
        self.input = MagicMock(name="input")
        self.input.click.side_effect = WebDriverException("element click intercepted")
        self.input.find_element.return_value = self.parent
        self.input.is_selected.side_effect = lambda: self.on
        self.labels = [self._clickable(name, works=name in working) for name in ("box", "caption")]

    def _clickable(self, name, works):
        el = MagicMock(name=name)

        def click():
            self.clicks.append(name)
            if works:
                self.on = not self.on

        el.click.side_effect = click
        return el

    def run(self, locator=None, value=True, hidden=True):
        scripts = []
        with patch.object(
            actions.checkbox, "is_checked", side_effect=lambda el: self.on
        ), patch.object(actions, "_labels_nearest_first", return_value=self.labels), patch.object(
            actions, "_is_visually_hidden", return_value=hidden
        ), patch.object(actions, "_STATE_WAIT_S", 0), patch.object(
            actions.javascript, "execute_javascript", side_effect=lambda s, *a: scripts.append(s)
        ):
            actions.checkbox_set(self.input, locator, value=value)
        return scripts


def test_the_first_label_that_changes_the_state_ends_the_sequence():
    box = _Box(working=("box",))
    assert box.run() == []
    assert box.clicks == ["box"]


def test_the_next_label_is_clicked_when_the_first_changes_nothing():
    box = _Box(working=("caption",))
    assert box.run() == []
    assert box.clicks == ["box", "caption"]


def test_labels_that_change_nothing_leave_the_steps_that_were_there():
    box = _Box()
    assert box.run() == ["arguments[0].checked=true"]
    assert box.clicks == ["box", "caption", "parent"]


def test_a_label_that_refuses_the_click_is_skipped():
    box = _Box(working=("caption",))
    box.labels[0].click.side_effect = WebDriverException("element not interactable")
    assert box.run() == []
    assert box.clicks == ["caption"]


def test_a_parent_label_is_clicked_as_before_and_the_labels_are_not_asked():
    box = _Box(parent_tag="label")
    box.on = False
    box.parent.click.side_effect = lambda: setattr(box, "on", True)
    assert box.run() == []
    assert box.clicks == []


def test_a_locator_click_that_changes_the_state_ends_the_sequence():
    box = _Box(working=("box",))
    locator = MagicMock(name="locator")
    locator.click.side_effect = lambda: setattr(box, "on", True)
    assert box.run(locator=locator) == []
    assert box.clicks == []


def test_the_labels_follow_a_locator_click_that_changes_nothing():
    box = _Box(working=("box",))
    locator = MagicMock(name="locator")
    assert box.run(locator=locator) == []
    locator.click.assert_called_once_with()
    assert box.clicks == ["box"]
    box.input.find_element.assert_not_called()


def test_an_input_that_accepts_the_click_gets_nothing_more():
    box = _Box(working=("box",))
    box.input.click.side_effect = None
    with patch.object(actions.checkbox, "is_checked", return_value=False) as state:
        with patch.object(actions, "_labels_nearest_first") as labels:
            actions.checkbox_set(box.input, None, value=True)
    assert state.call_count == 1
    labels.assert_not_called()
    assert box.clicks == []


def test_the_state_is_waited_for_and_then_given_up():
    clock = [100.0]
    states = iter([False, False, True])
    with patch.object(actions.time, "time", side_effect=lambda: clock[0]), patch.object(
        actions.time, "sleep", side_effect=lambda s: clock.__setitem__(0, clock[0] + s)
    ), patch.object(actions.checkbox, "is_checked", side_effect=lambda el: next(states)):
        assert actions._state_reached(MagicMock(), True) is True
    assert round(clock[0] - 100.0, 2) == 0.1
    with patch.object(actions.time, "time", side_effect=lambda: clock[0]), patch.object(
        actions.time, "sleep", side_effect=lambda s: clock.__setitem__(0, clock[0] + s)
    ), patch.object(actions.checkbox, "is_checked", return_value=False):
        start = clock[0]
        assert actions._state_reached(MagicMock(), True) is False
    assert actions._STATE_WAIT_S <= round(clock[0] - start, 2) <= actions._STATE_WAIT_S + 0.05


def test_a_stale_input_counts_as_not_yet():
    with patch.object(actions, "_STATE_WAIT_S", 0), patch.object(
        actions.checkbox, "is_checked", side_effect=WebDriverException("stale")
    ):
        assert actions._state_reached(MagicMock(), True) is False


def test_the_labels_script_orders_wrapping_then_same_parent_then_others():
    box = MagicMock(name="input")
    with patch.object(actions.javascript, "execute_javascript", return_value=["a", "b"]) as run:
        assert actions._labels_nearest_first(box) == ["a", "b"]
    script, element = run.call_args.args
    assert element is box
    assert "el.labels" in script
    assert "label.contains(el)" in script
    assert "label.parentElement === el.parentElement ? 1 : 2" in script


def test_no_labels_and_driver_errors_give_an_empty_list():
    with patch.object(actions.javascript, "execute_javascript", return_value=None):
        assert actions._labels_nearest_first(MagicMock()) == []
    with patch.object(
        actions.javascript, "execute_javascript", side_effect=WebDriverException("stale")
    ):
        assert actions._labels_nearest_first(MagicMock()) == []
