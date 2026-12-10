# -*- coding: utf-8 -*-
"""Which elements DragDrop takes as its source and its target.

- The source: an element whose whole text is the locator wins over one that only
  contains it. Without an exact match, the elements containing it are taken.
- The target given as xpath: its first match. `index` counts the draggable
  elements, and used to be applied to the matches of the target xpath as well.
"""
from unittest.mock import MagicMock, patch

from QWeb.internal import dragdrop
from QWeb.keywords import dragdrop as dragdrop_keywords


def _el(text):
    el = MagicMock(name=text)
    el.text = text
    return el


def test_the_whole_text_wins_over_a_text_that_contains_it():
    alias, owner = _el("Owner Alias"), _el("Owner")
    assert dragdrop._find_matches([alias, owner], "Owner") == [owner]


def test_white_space_does_not_decide():
    alias, owner = _el("Owner Alias"), _el("  Owner\n")
    assert dragdrop._find_matches([alias, owner], "Owner") == [owner]


def test_without_an_exact_match_the_containing_elements_are_taken_in_order():
    alias, owner, other = _el("Owner Alias"), _el("Owner Name"), _el("Status")
    assert dragdrop._find_matches([alias, owner, other], "Owner") == [alias, owner]


def test_no_match_is_none():
    assert dragdrop._find_matches([_el("Status"), _el("")], "Owner") is None


def _drag(target_locator, **kwargs):
    with patch.object(dragdrop_keywords.dragdrop, "get_draggable_element", return_value="source"), \
            patch.object(dragdrop_keywords.element, "get_unique_element_by_xpath",
                         return_value="target") as by_xpath, \
            patch.object(dragdrop_keywords.internal_text, "get_text_using_anchor",
                         return_value="target") as by_text, \
            patch.object(dragdrop_keywords, "_get_coordinates", return_value=(10, 10)), \
            patch.object(dragdrop_keywords, "pyautogui"):
        # the keyword without its timeout decorator, which needs an open browser
        dragdrop_keywords.drag_drop.__wrapped__("Owner", target_locator, **kwargs)
    return by_xpath, by_text


def test_an_xpath_target_is_its_first_match_whatever_the_source_index():
    by_xpath, _ = _drag("//div[@class='zone']", index=3)
    by_xpath.assert_called_once_with("//div[@class='zone']", index=0)


def test_an_xpath_target_with_the_default_index():
    by_xpath, _ = _drag("xpath=//div[@class='zone']")
    by_xpath.assert_called_once_with("xpath=//div[@class='zone']", index=0)


def test_a_text_target_is_found_by_text_as_before():
    by_xpath, by_text = _drag("Columns", index=3)
    by_xpath.assert_not_called()
    by_text.assert_called_once()
