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
"""actions.wd_click when the driver refuses a click as intercepted.

The script click that replaces it stays. A warning now names the element the
driver says would have received the click.
"""

from unittest.mock import MagicMock, patch

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    ElementNotInteractableException,
)

from QWeb.internal import actions

_INTERCEPTED = (
    'element click intercepted: Element <a title="New" class="action">...</a> '
    "is not clickable at point (1256, 201). Other element would receive the click: "
    '<div class="panel" data-id="722"></div>\n'
    "  (Session info: chrome=148.0.7778.96)"
)
_COVER = '<div class="panel" data-id="722">'
_INTERCEPTED_FIREFOX = (
    'Element <a class="action" title="New"> is not clickable at point (1256,201) '
    'because another element <div class="panel" data-id="722"> obscures it'
)


def _click(side_effect, **kwargs):
    el = MagicMock()
    el.click.side_effect = side_effect
    with patch.object(actions, "js_click") as js, patch.object(actions.logger, "warn") as warn:
        actions.wd_click(el, **kwargs)
    return js, warn


def test_intercepted_click_names_the_covering_element_and_script_clicks():
    js, warn = _click(ElementClickInterceptedException(_INTERCEPTED))
    js.assert_called_once()
    message = warn.call_args[0][0]
    assert _COVER in message and "script click" in message


def test_intercepted_click_names_the_covering_element_in_firefox_wording():
    js, warn = _click(ElementClickInterceptedException(_INTERCEPTED_FIREFOX))
    js.assert_called_once()
    message = warn.call_args[0][0]
    assert f"Click intercepted: {_COVER} would receive it" in message


def test_intercepted_click_without_a_named_element():
    js, warn = _click(ElementClickInterceptedException("element click intercepted"))
    js.assert_called_once()
    assert "another element" in warn.call_args[0][0]


def test_other_click_failures_stay_quiet():
    js, warn = _click(ElementNotInteractableException("not interactable"))
    js.assert_called_once()
    warn.assert_not_called()


def test_a_click_that_works_reports_nothing():
    js, warn = _click(None)
    js.assert_not_called()
    warn.assert_not_called()


def test_intercepted_click_with_the_fallback_off_says_no_click_was_made():
    js, warn = _click(ElementClickInterceptedException(_INTERCEPTED), js_click=False)
    js.assert_not_called()
    assert "No click was made" in warn.call_args[0][0]
