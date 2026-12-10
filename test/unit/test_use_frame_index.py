# -*- coding: utf-8 -*-
"""UseFrame with a number: the frame at that position, counted from 1."""
from unittest.mock import MagicMock, patch

import pytest
from selenium.common.exceptions import NoSuchFrameException

from QWeb.keywords import frame as frame_keywords


def _use_frame(locator, frames):
    driver = MagicMock(name="driver")
    with patch.object(frame_keywords.frame, "wait_page_loaded"), \
            patch.object(frame_keywords.javascript, "execute_javascript",
                         return_value=frames) as script, \
            patch.object(frame_keywords.browser, "get_current_browser", return_value=driver):
        frame_keywords.use_frame(locator)
    return driver, script


def test_a_number_switches_to_that_frame():
    driver, script = _use_frame("2", ["first", "second"])
    driver.switch_to.frame.assert_called_once_with("second")
    # the script must hand its result back: without `return` the driver got None,
    # which switches to the top document
    assert script.call_args[0][0].startswith("return ")


def test_the_first_frame_is_number_one():
    driver, _ = _use_frame("1", ["first", "second"])
    driver.switch_to.frame.assert_called_once_with("first")


@pytest.mark.parametrize("locator", ["0", "3", "-1"])
def test_a_number_with_no_frame_is_an_error(locator):
    with pytest.raises(NoSuchFrameException, match=r"No frame at index .* \(2 frame\(s\) on the page\)"):
        _use_frame(locator, ["first", "second"])


def test_an_xpath_is_looked_up_as_before():
    driver = MagicMock(name="driver")
    with patch.object(frame_keywords.frame, "wait_page_loaded"), \
            patch.object(frame_keywords.element, "get_unique_element_by_xpath",
                         return_value="by xpath") as find, \
            patch.object(frame_keywords.browser, "get_current_browser", return_value=driver):
        frame_keywords.use_frame("//iframe")
    find.assert_called_once_with("//iframe")
    driver.switch_to.frame.assert_called_once_with("by xpath")
