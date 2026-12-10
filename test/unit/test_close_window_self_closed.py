# -*- coding: utf-8 -*-
"""CloseWindow when the current window has already closed itself.

A popup that closes itself leaves the driver on a window that no longer exists.
CloseWindow then closed the window that was left: with one window left, the last
one, and the session with it. Now it closes nothing and moves to an open window.
"""
from unittest.mock import MagicMock, patch

from selenium.common.exceptions import NoSuchWindowException

from QWeb.keywords import window as window_keywords


def _close_window(handles, current):
    """Run CloseWindow with `handles` open; `current` is a handle or an exception."""
    driver = MagicMock(name="driver")
    remaining = list(handles)

    def close():
        remaining.remove(current)

    driver.close.side_effect = close
    internal = window_keywords.window
    current_handle = MagicMock(side_effect=current if isinstance(current, Exception) else None,
                               return_value=current)
    with patch.object(window_keywords.browser, "get_current_browser", return_value=driver), \
            patch.object(window_keywords.browser, "remove_from_browser_cache") as uncache, \
            patch.object(window_keywords.util, "is_safari", return_value=False), \
            patch.object(internal, "get_window_handles", side_effect=lambda: list(remaining)), \
            patch.object(internal, "get_current_window_handle", current_handle), \
            patch.object(internal, "switch_to_window") as switch, \
            patch.object(internal, "get_url", return_value="about:blank"):
        window_keywords.close_window()
    return driver, switch, uncache


def test_a_window_that_closed_itself_is_not_closed_again():
    driver, switch, uncache = _close_window(["main"], NoSuchWindowException("target window closed"))
    driver.close.assert_not_called()
    uncache.assert_not_called()
    switch.assert_called_once_with("main")


def test_a_current_handle_that_is_no_longer_open_is_treated_the_same():
    driver, switch, _ = _close_window(["main", "other"], "gone")
    driver.close.assert_not_called()
    switch.assert_called_once_with("other")


def test_no_window_left_is_not_an_error():
    driver, switch, _ = _close_window([], NoSuchWindowException("target window closed"))
    driver.close.assert_not_called()
    switch.assert_not_called()


def test_the_only_window_is_closed_as_before():
    driver, switch, uncache = _close_window(["main"], "main")
    driver.close.assert_called_once()
    uncache.assert_called_once_with(driver)
    switch.assert_not_called()


def test_one_of_two_windows_is_closed_as_before():
    driver, switch, _ = _close_window(["main", "popup"], "popup")
    driver.close.assert_called_once()
    switch.assert_called_once_with("main")
