# -*- coding: utf-8 -*-
"""The search through child frames reads FrameTimeout as seconds.

The setting holds what stored it: the "10s" default, a time string from
SetConfig, or the float the timeout decorator leaves behind. The search added it
to time.time(), so a stored string raised TypeError when a keyword without the
decorator was the first to search through frames.
"""
from unittest import mock

import pytest

from QWeb.internal import frame
from QWeb.internal.config_defaults import CONFIG
from QWeb.internal.exceptions import QWebElementNotFoundError


class _SwitchTo:
    def default_content(self):
        pass

    def frame(self, _frame):
        pass

    def parent_frame(self):
        pass


class _Driver:
    capabilities = {"browserName": "chrome"}

    def __init__(self):
        self.switch_to = _SwitchTo()


@pytest.fixture(autouse=True)
def _stored_frame_timeout():
    CONFIG.reset_value("FrameTimeout")
    yield
    CONFIG.reset_value("FrameTimeout")


def _search_with_no_match(safari=False):
    @frame.all_frames
    def finder(**_kwargs):
        raise QWebElementNotFoundError("not in this document")

    with mock.patch.object(frame.browser, "get_current_browser", return_value=_Driver()), \
            mock.patch.object(frame.util, "is_safari", return_value=safari), \
            mock.patch.object(frame.fc, "check_frames", return_value=[]):
        finder()


def test_the_default_is_stored_as_a_time_string():
    assert isinstance(CONFIG["FrameTimeout"], str)


@pytest.mark.parametrize("stored", [None, "1s", "1", "300ms", 0.2])
@pytest.mark.parametrize("safari", [False, True])
def test_the_search_takes_any_stored_form(stored, safari):
    if stored is not None:
        CONFIG.set_value("FrameTimeout", stored)
    else:
        CONFIG.set_value("FrameTimeout", "1s")  # the default "10s" in a shorter form
    # the miss on the top document starts the search through frames; with no child
    # frame it ends with the same miss. A stored string raised TypeError first.
    with pytest.raises(QWebElementNotFoundError):
        _search_with_no_match(safari)
