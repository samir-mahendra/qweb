// JS_FOCUS_CLICK
// Marks the last pointer action as the click that only focused a field for a typing keyword.
// wait_status_lite.js then starts no DOM-quiet window at it and looks for no request of it.
return (function () {
	var m = window.__xhrMon;
	if (m && m.lastPointerTs) m.focusClickTs = m.lastPointerTs;
	return true;
})();
