// JS_STATUS_LITE
// Lightweight status (no spinner logic here anymore)
return (function (quietMs) {
	var ready = (document.readyState === "complete");

	var jqActive = null;
	try {
		if (typeof jQuery !== "undefined" && jQuery && typeof jQuery.active === "number") jqActive = jQuery.active;
	} catch(e){}

	var pending = 0, last = performance.now();
	try {
		pending = (window.__xhrMon && typeof window.__xhrMon.pending === "number") ? window.__xhrMon.pending : 0;
		last    = (window.__xhrMon && window.__xhrMon.lastMutationTs) ? window.__xhrMon.lastMutationTs : last;
	} catch(e){}

	// A pointer action starts the DOM-quiet window, and while no request has followed it, its request
	// may still be about to start. The click that only focused a field for a typing keyword is not
	// such an action (focusClickTs, set by xhr.focus_click_is_no_action).
	var clickUnanswered = false;
	try {
		var m = window.__xhrMon;
		var pointer = (m && m.lastPointerTs && m.lastPointerTs !== m.focusClickTs) ? m.lastPointerTs : 0;
		if (pointer && pointer > last) last = pointer;
		clickUnanswered = pointer > 0 && pointer > (m.lastReqStartTs || 0);
	} catch(e){}

	var now = performance.now();
	var domQuiet = (now - last) >= (quietMs || 400);
	var networkIdle = (pending === 0) && (jqActive === null || jqActive === 0);
	var idle = ready && networkIdle && domQuiet;

	return {
		idle: idle,
		ready: ready,
		networkIdle: networkIdle,
		domQuiet: domQuiet,
		pending: pending,
		jqActive: jqActive,
		clickUnanswered: clickUnanswered
	};
})(arguments[0]);
