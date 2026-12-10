# -*- coding: utf-8 -*-
"""table.resolve_cell: the cell behind table coordinates, for TypeText, ClickCheckbox and DropDown.

- partial_match reaches the lookup, as in ClickCell; other keyword arguments do not.
- Without UseTable the error is QWebInstanceDoesNotExistError. The three callers
  used to call update_table() on None first, which is an AttributeError.
"""
from unittest.mock import MagicMock, patch

import pytest

from QWeb.internal import checkbox, dropdown, input_, table
from QWeb.internal.exceptions import QWebInstanceDoesNotExistError


@pytest.fixture
def active_table():
    previous = table.Table.ACTIVE_TABLE
    active = MagicMock(spec=table.Table)
    active.update_table.return_value = active
    active.get_table_cell.return_value = "cell"
    table.Table.ACTIVE_TABLE = active
    yield active
    table.Table.ACTIVE_TABLE = previous


@pytest.fixture
def no_table():
    previous = table.Table.ACTIVE_TABLE
    table.Table.ACTIVE_TABLE = None  # type: ignore[assignment]
    yield
    table.Table.ACTIVE_TABLE = previous


def test_partial_match_reaches_the_lookup(active_table):
    assert table.resolve_cell("r1/c?Name", "1", partial_match=False) == "cell"
    active_table.update_table.assert_called_once()
    active_table.get_table_cell.assert_called_once_with("r1/c?Name", "1", partial_match=False)


def test_the_setting_is_the_default(active_table):
    table.resolve_cell("r1c1")
    assert active_table.get_table_cell.call_args.kwargs == {
        "partial_match": table.CONFIG["PartialMatch"]}


def test_other_arguments_do_not_reach_the_lookup(active_table):
    table.resolve_cell("r1c1", "2", partial_match=True, css="input", timeout=3)
    active_table.get_table_cell.assert_called_once_with("r1c1", "2", partial_match=True)


def test_without_usetable_the_error_says_so(no_table):
    with pytest.raises(QWebInstanceDoesNotExistError, match="UseTable"):
        table.resolve_cell("r1c1")


def test_typetext_passes_its_arguments(active_table):
    with patch.object(input_.element, "get_element_from_childnodes", return_value=["input"]):
        assert input_.get_input_elements_from_all_documents(
            "r1/c?Name", "1", timeout=1, index=1, partial_match=False) == "input"
    assert active_table.get_table_cell.call_args.kwargs == {"partial_match": False}


def test_clickcheckbox_passes_its_arguments(active_table):
    with patch.object(checkbox.element, "get_element_from_childnodes", return_value=["box"]):
        found = checkbox.get_checkbox_elements_from_all_documents(
            "r1/c?Active", "1", index=1, partial_match=False)
    assert found == ("box", "cell")
    assert active_table.get_table_cell.call_args.kwargs == {"partial_match": False}


def test_dropdown_passes_its_arguments(active_table):
    with patch.object(dropdown.element, "get_element_from_childnodes", return_value=["select"]), \
            patch.object(dropdown.element, "draw_borders"), \
            patch.object(dropdown, "Select", side_effect=lambda el: el):
        dropdown.get_dd_elements_from_all_documents("r1/c?Type", "1", index=1, partial_match=False)
    assert active_table.get_table_cell.call_args.kwargs == {"partial_match": False}


@pytest.mark.parametrize("call", [
    lambda: input_.get_input_elements_from_all_documents("r1c1", "1", timeout=1, index=1),
    lambda: checkbox.get_checkbox_elements_from_all_documents("r1c1", "1", index=1),
    lambda: dropdown.get_dd_elements_from_all_documents("r1c1", "1", index=1),
])
def test_the_three_keywords_without_usetable(no_table, call):
    with pytest.raises(QWebInstanceDoesNotExistError):
        call()
