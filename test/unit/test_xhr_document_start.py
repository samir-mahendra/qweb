# -*- coding: utf-8 -*-
"""xhr.register_monitor_at_document_start: the request monitor as a document-start script.

What is locked:

- nothing is registered unless the setting MonitorPageLoad is on (off by default);
- a change of the setting takes effect with the next wait or GoTo: switched on, the open
  browser is registered; switched off or reset, the script is taken out again;
- the script is registered once per window of a browser session, before GoTo loads the page;
- a browser without the CDP command, or one that refuses it, changes nothing and
  is not asked again;
- nothing is registered with WaitStrategy legacy, or with no browser open;
- the registered source runs as a plain script and installs the monitor.
"""
import shutil
import subprocess
from unittest.mock import MagicMock, patch

import pytest
from selenium.common.exceptions import WebDriverException

from QWeb.internal import xhr
from QWeb.internal.exceptions import QWebDriverError
from QWeb.keywords import config, window

NODE = shutil.which("node")


@pytest.fixture(autouse=True)
def _setting_on():
    """Every test starts with the setting on, no browser open and no session registered."""
    xhr._DOC_START_SESSIONS.clear()
    config.set_config("MonitorPageLoad", True)
    yield
    config.reset_config("MonitorPageLoad")
    config.reset_config("WaitStrategy")
    xhr._DOC_START_SESSIONS.clear()


def _driver(session_id="s1", window="w1"):
    driver = MagicMock(name="driver")
    driver.session_id = session_id
    driver.current_window_handle = window
    return driver


def _driver_with_identifier(session_id="s1", identifier="7"):
    driver = _driver(session_id)
    driver.execute_cdp_cmd.return_value = {"identifier": identifier}
    return driver


def _registered(driver):
    return [c for c in driver.execute_cdp_cmd.call_args_list
            if c.args[0] == "Page.addScriptToEvaluateOnNewDocument"]


def _removed(driver):
    return [c for c in driver.execute_cdp_cmd.call_args_list
            if c.args[0] == "Page.removeScriptToEvaluateOnNewDocument"]


def test_off_by_default_registers_nothing():
    config.reset_config("MonitorPageLoad")
    assert config.get_config("MonitorPageLoad") is False
    driver = _driver()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver), \
            patch.object(window.browser, "get_current_browser", return_value=driver), \
            patch.object(xhr.javascript, "execute_javascript", return_value=True):
        xhr.register_monitor_at_document_start()
        xhr.setup_xhr_monitor()
        window.go_to("http://example.test/")
    assert not driver.execute_cdp_cmd.called
    assert not xhr._DOC_START_SESSIONS


def test_switched_on_with_the_browser_open_the_next_wait_registers():
    config.reset_config("MonitorPageLoad")
    driver = _driver_with_identifier()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver), \
            patch.object(xhr.javascript, "execute_javascript", return_value=True):
        xhr.setup_xhr_monitor()
        assert not driver.execute_cdp_cmd.called
        config.set_config("MonitorPageLoad", True)
        xhr.setup_xhr_monitor()
        xhr.setup_xhr_monitor()
    assert len(_registered(driver)) == 1
    assert xhr._DOC_START_SESSIONS == {"s1": {"w1": "7"}}


def test_switched_off_the_next_wait_takes_the_script_out_again():
    driver = _driver_with_identifier()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver), \
            patch.object(xhr.javascript, "execute_javascript", return_value=True):
        xhr.setup_xhr_monitor()
        config.set_config("MonitorPageLoad", False)
        xhr.setup_xhr_monitor()
        xhr.setup_xhr_monitor()
    removed = _removed(driver)
    assert len(removed) == 1
    assert removed[0].args[1] == {"identifier": "7"}
    assert not xhr._DOC_START_SESSIONS


def test_reset_config_takes_the_script_out_again():
    driver = _driver_with_identifier()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver):
        xhr.register_monitor_at_document_start()
        config.reset_config()
        xhr.register_monitor_at_document_start()
    assert len(_removed(driver)) == 1
    assert not xhr._DOC_START_SESSIONS


def test_the_legacy_wait_takes_the_script_out_and_the_enhanced_wait_puts_it_back():
    driver = _driver_with_identifier()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver):
        xhr.register_monitor_at_document_start()
        config.set_config("WaitStrategy", "legacy")
        xhr.register_monitor_at_document_start()
        assert len(_removed(driver)) == 1
        config.set_config("WaitStrategy", "enhanced")
        xhr.register_monitor_at_document_start()
    assert len(_registered(driver)) == 2


def test_setting_it_with_no_browser_open_is_not_an_error():
    config.reset_config("MonitorPageLoad")
    with patch.object(xhr.browser, "get_current_browser",
                      side_effect=QWebDriverError("No browser open")):
        config.set_config("MonitorPageLoad", True)
        xhr.register_monitor_at_document_start()
        config.set_config("MonitorPageLoad", False)
        xhr.register_monitor_at_document_start()
    assert not xhr._DOC_START_SESSIONS


def test_registered_once_per_window():
    driver = _driver()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver):
        xhr.register_monitor_at_document_start()
        xhr.register_monitor_at_document_start()
    calls = _registered(driver)
    assert len(calls) == 1
    assert calls[0].args[1] == {"source": xhr._DOC_START_SOURCE}


def test_each_session_is_registered():
    first, second = _driver("s1"), _driver("s2")
    with patch.object(xhr.browser, "get_current_browser", side_effect=[first, second, first]):
        xhr.register_monitor_at_document_start()
        xhr.register_monitor_at_document_start()
        xhr.register_monitor_at_document_start()
    assert len(_registered(first)) == 1
    assert len(_registered(second)) == 1


def test_each_window_of_a_session_is_registered():
    """The browser keeps the script per window: a window opened later needs its own."""
    driver = _driver_with_identifier()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver):
        xhr.register_monitor_at_document_start()
        driver.current_window_handle = "w2"
        driver.execute_cdp_cmd.return_value = {"identifier": "8"}
        xhr.register_monitor_at_document_start()
        xhr.register_monitor_at_document_start()
    assert len(_registered(driver)) == 2
    assert xhr._DOC_START_SESSIONS == {"s1": {"w1": "7", "w2": "8"}}


def test_a_browser_without_cdp_changes_nothing():
    driver = MagicMock(name="firefox", spec=["session_id", "current_window_handle"])
    driver.session_id = "s1"
    with patch.object(xhr.browser, "get_current_browser", return_value=driver):
        xhr.register_monitor_at_document_start()
        xhr.register_monitor_at_document_start()
    assert xhr._DOC_START_SESSIONS == {"s1": None}


def test_a_refused_command_is_not_an_error_and_is_not_repeated():
    driver = _driver()
    driver.execute_cdp_cmd.side_effect = WebDriverException("unknown command")
    with patch.object(xhr.browser, "get_current_browser", return_value=driver):
        xhr.register_monitor_at_document_start()
        xhr.register_monitor_at_document_start()
    assert driver.execute_cdp_cmd.call_count == 1


def test_nothing_is_registered_with_the_legacy_wait():
    driver = _driver()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver):
        config.set_config("WaitStrategy", "legacy")
        xhr.register_monitor_at_document_start()
    assert not driver.execute_cdp_cmd.called
    assert not xhr._DOC_START_SESSIONS


def test_no_browser_open_is_not_an_error():
    with patch.object(xhr.browser, "get_current_browser",
                      side_effect=QWebDriverError("No browser open")):
        xhr.register_monitor_at_document_start()
    assert not xhr._DOC_START_SESSIONS


def test_the_first_wait_registers_too():
    """A browser QWeb did not open with OpenBrowser (BROWSER_REUSE) is registered at its first wait."""
    driver = _driver()
    with patch.object(xhr.browser, "get_current_browser", return_value=driver), \
            patch.object(xhr.javascript, "execute_javascript", return_value=True) as run:
        assert xhr.setup_xhr_monitor() is True
    assert len(_registered(driver)) == 1
    run.assert_called_once_with(xhr.JS_INSTALL_MONITOR)


def test_goto_registers_before_it_loads_the_page():
    driver = _driver()
    order = []
    driver.execute_cdp_cmd.side_effect = lambda *a, **k: order.append("register")
    driver.get.side_effect = lambda url: order.append("get")
    with patch.object(xhr.browser, "get_current_browser", return_value=driver), \
            patch.object(window.browser, "get_current_browser", return_value=driver):
        window.go_to("http://example.test/")
        window.go_to("http://example.test/next")
    assert order == ["register", "get", "get"]


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_the_registered_source_runs_as_a_script_and_installs_the_monitor():
    """A document-start script is not a function body: the monitor's top-level
    `return` must be wrapped, or the browser throws a SyntaxError on every page."""
    stub = r"""
const window = {
  XMLHttpRequest: function () {},
  fetch: function () { return Promise.resolve(); },
};
window.XMLHttpRequest.prototype = { open() {}, send() {} };
globalThis.window = window;
globalThis.XMLHttpRequest = window.XMLHttpRequest;
globalThis.document = {};
"""
    script = stub + xhr._DOC_START_SOURCE + "\nprocess.stdout.write(String(window.__xhrMon.installed));"
    out = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=30, check=False)
    assert out.returncode == 0, out.stderr
    assert out.stdout == "true"
