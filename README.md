# Proposed changes to QWeb

This branch holds no code. It lists the changes I would like to offer to QWeb, one branch each, and has
one page per branch that says what the change does and why I want it.

`monitor_sync_xhr_pending` is merged ([#239](https://github.com/qentinelqi/qweb/pull/239)). For the others
I would rather hear first which ones you want, and which you do not like, and open pull requests only for
those.

## How to read this

- **Each change is its own branch**, cut from `master`. It holds the code change and its tests, nothing else.
- **Three branches of wave 1 build on your branch `improve_waits_on_click_click_click_pattern`.** Each is cut from its head (`d21f73e`) and adds one commit, so a pull request from it into your branch shows that commit only.
- **Each branch has a page here**, named after the branch. The branch name in the tables below links to it. The page has the same sections as a pull request would: what, why, what does not change, how to reproduce, tests.
- **Each branch has a test page that needs no outside site.** Its robot file fails on `master` and passes on the branch. The page gives both counts. The wait branches need a request that takes time, so their test pages come with a small Flask app and carry the `FLASK` tag, like `serial/xhr.robot`.
- **A few branches build on another one.** The table says so in "Needs".
- **"Item" is the number among your 22 review items**, the numbering my letter of 24 November and your answer to it use. An empty cell means the change was not among them.
- **Checked on every branch:** the unit suite, the whole acceptance suite (macOS, Chrome 157), `ruff`, `flake8`, `pylint` and `mypy` on the touched files.

To try one:

```
git fetch https://github.com/samir-mahendra/qweb.git <branch>
git checkout FETCH_HEAD
cd test && python -m robot -v BROWSER:chrome -s <its suite name> acceptance
```

## Wave 1: the wait before a keyword

Changes to the `enhanced` wait, as they stand after your two answers on the wait. One is merged. You said
yes to three, which sit on your branch `improve_waits_on_click_click_click_pattern`. One is withdrawn. Two
older ones are replaced. The withdrawn and replaced ones stay on the fork as I sent them.

| Item | Branch | What it does | Needs |
|---|---|---|---|
| 4 | [`monitor_sync_xhr_pending`](wave1-monitor_sync_xhr_pending.md) | **Merged, #239.** A synchronous `XMLHttpRequest` is no longer counted. Today it is counted after `send()` has returned, so it is never uncounted, `pending` stays at 1, and every later keyword waits out `XHRTimeout`. | |
| 4 | [`click_mark_alert_guard`](wave1-click_mark_alert_guard.md) | On your click branch the click mark is not written while an alert is open. Without it a click that opens an alert loses the alert, and 12 tests of your acceptance suite fail. | your branch `improve_waits_on_click_click_click_pattern` |
| 4 | [`click_rule_test_page`](wave1-click_rule_test_page.md) | A test page and three tests for your click rule. No change to QWeb's code. | your branch `improve_waits_on_click_click_click_pattern` |
| 4 | [`first_wait_after_load`](wave1-first_wait_after_load.md) | The first wait on a document is watched like the wait after a click, so the first keyword after a load waits for requests that start a moment later. Seven lines, the same in every browser. It works by timing. | your branch `improve_waits_on_click_click_click_pattern` |

Withdrawn:

| Item | Branch | Why |
|---|---|---|
| 4 | [`monitor_page_load_setting`](wave1-monitor_page_load_setting.md) | A setting, `MonitorPageLoad`, that installed the request monitor at document start on Chrome and Edge. You chose `first_wait_after_load` with a verify after `GoTo`, and no new setting. |

Replaced:

| Item | Branch | Replaced by |
|---|---|---|
| 4 | [`monitor_at_document_start`](wave1-monitor_at_document_start.md) | `monitor_page_load_setting`. The old branch did the same for every Chromium browser with no setting, and with Selenium 4.32 or later it breaks `OpenBrowser` on Firefox. |
| 4 | [`wait_for_click_request`](wave1-wait_for_click_request.md) | Your branch `improve_waits_on_click_click_click_pattern`, which does on my cases what this one did. |

## Wave 2: bug fixes

Nothing changes on a page where the keyword works today.

| Item | Branch | What it does | Needs |
|---|---|---|---|
| 11 | [`gettext_tag_shadow_dom`](wave2-gettext_tag_shadow_dom.md) | `GetText` with `tag=` and `ShadowDOM` on: the value is matched as it is with `ShadowDOM` off, and a value that is not found raises the normal not-found error, not `IndexError`. | |
| 14 | [`covered_click_warning`](wave2-covered_click_warning.md) | When the driver refuses a click because another element covers the target, the log names the covering element. | |
|  | [`useframe_by_index`](wave2-useframe_by_index.md) | `UseFrame <number>` switches to that frame. Today the script has no `return`, so it switches to the top document. | |
| 16 | [`frametimeout_seconds`](wave2-frametimeout_seconds.md) | The frame search reads `FrameTimeout` as seconds where it uses it, so the default string cannot make it fail. | |
|  | [`clickable_scripts_guards`](wave2-clickable_scripts_guards.md) | Two errors in the clickable scripts: a call to `node.type(...)` that throws for every input, and an `<a>` inside SVG whose `innerText` is null. | |
|  | [`svg_item_elements`](wave2-svg_item_elements.md) | The item keywords reach SVG elements: tag names are compared without case, and a script click works on an element that has no `.click()`. | |
|  | [`closewindow_self_closed`](wave2-closewindow_self_closed.md) | `CloseWindow` when the current window has already closed itself: it moves to a window that is still open and does not close the main one. | |
| 18, 19 | [`table_coordinate_kwargs`](wave2-table_coordinate_kwargs.md) | `TypeText`, `ClickCheckbox` and `DropDown` with a table coordinate pass their arguments on (`partial_match`), through one shared function in place of three copies. | |
| 13 | [`dragdrop_finder_fixes`](wave2-dragdrop_finder_fixes.md) | `DragDrop`: an exact source text wins over a partial one, and an XPath target takes its own first match, not the source's `index`. | |

## Wave 3: changes in behaviour

These are the ones from my letter of 24 November. Each changes what a keyword does on some pages, so
each page says exactly where. A name that is a link is on the fork. The others are not built yet.

| Item | Branch | What it does | Needs |
|---|---|---|---|
| 8 | [`typetext_clear_input_event`](wave3-typetext_clear_input_event.md) | `TypeText` announces its clear with an `input` event, so a field that keeps its own copy of the value learns that it was cleared. | |
| 8 | [`typetext_reclear_on_focus`](wave3-typetext_reclear_on_focus.md) | `TypeText` clears a second time when the field has put its old value back on focus. A field outside a shadow tree that keeps the clear gets nothing extra. | `typetext_clear_input_event` |
| 8 | [`typetext_range_input`](wave3-typetext_range_input.md) | `TypeText` on a range input sets the value and sends `input` and `change`. Keys cannot set a slider. | |
| 2 | [`checkbox_hidden_native_input`](wave3-checkbox_hidden_native_input.md) | `ClickCheckbox <text>` finds a native checkbox that is hidden while the box drawn for it is visible. Today it ticks the nearest visible checkbox and passes. | |
| 10 | [`checkbox_label_sequence`](wave3-checkbox_label_sequence.md) | When the driver refuses a click on the input, the labels of the input are clicked, the nearest first, with a moment for the state after each. An input that accepts the click is handled as before. | |
| 16 | [`scrollto_shadow_scroller`](wave3-scrollto_shadow_scroller.md) | `ScrollTo` finds the scroll container when the locator text is inside a shadow root and the container is outside it. One line. | |
| 16 | `scroll_by_pixels` | `Scroll` takes `amount=<pixels>`, as a named argument only, so existing calls keep their meaning. | |
| 13 | `doubleclick_centered` | `doubleclick=True` scrolls its element to the middle of the view first, so the double-click cannot land on a docked footer. | |
| 13 | `dragmode_webdriver` | A setting `DragMode webdriver`: `DragDrop` with WebDriver pointer actions in place of the real mouse. The default is unchanged. | |
| 17 | `frames_in_page_order` | Matches from the page and its visible frames are merged in reading order, and a numeric `anchor` counts across them. | |

Withdrawn from item 16 on 16 December, after I measured them on a test page:

- **My own wait between two `ScrollTo` steps.** It is faster than the fixed 0.5 s and not more reliable.
- **The default step of 0.8 of the container's height.** A script that passes `scroll_length` does not need it, and my recorder can write that argument.

## Wave 4: still being checked

Changes my fork has that were never in the review. I am checking each one first: I take it out of the
fork and replay the cases it was made for. One that is no longer needed is deleted and never becomes a
branch. This table lists the candidates; a row gets a branch name once its check has said "still needed".

| Candidate | What it does |
|---|---|
| Lightning-safe page walk | The finders walk the page without the DOM members that Salesforce Lightning replaces with its own. Same results on other pages. |
| Finders inside shadow roots | With `ShadowDOM` on, the attribute, label, child-node and CSS finders also search shadow roots. |
| Anchor by shared container | With `MultipleAnchors` on, the element nearest to an anchor is chosen by the deepest container they share, then by distance. |
| Anchor resolved per frame | `TypeText` resolves locator and anchor frame by frame when the anchor is not in the locator's frame. |
| DropDown finder | Prefers a visible `<select>`, matches `name` and `id`, searches all frames. |
| Whitespace in attribute values | Attribute matching collapses runs of whitespace on both sides. |
| ClickItem shortcut | Skips the shadow pass when the light DOM gave exactly one match. |
| Checkbox anchor | `ClickCheckbox` honours a text anchor when it finds the checkbox by its label. |
| Spinner inside shadow roots | `SpinnerCSS` also matches inside shadow roots. |
| Clickables inside shadow DOM | `button`, `a`, `label` and `role=tab` count as clickable inside shadow DOM. |

## For discussion: helpers for libraries built on QWeb

| Branch | What it is | Needs |
|---|---|---|
| `extension_library_helpers` | The functions my Salesforce and ServiceNow keyword libraries call in QWeb: a search for one control across frames and shadow roots, a click that survives a redrawn element, and the label rules. This one is not offered as it stands. It is here so that you can see what those libraries need, and say whether QWeb should have a supported place for it or whether it belongs in a package of its own. | the Lightning-safe page walk |

## Not offered

- **The wait my fork had before** (a mark after every action, and a heavier page monitor). Wave 1 replaces it, and I withdraw it, together with the wider mutation observer I offered in the letter.
- **Everything the review rejected.** It was removed from the fork in November.
