*** Settings ***
Documentation     The scripts that collect clickable elements, on a page where a text is both a
...               plain text and a button.
...               An SVG element with href has no innerText: the light DOM script threw on it, the
...               search for clickable elements was dropped for the whole page, and ClickText took
...               the first element with the text, clickable or not.
...               With ShadowDOM on, the script threw on every input, so an input button was not
...               among the clickable elements and the plain text was clicked.
Library           QWeb
Suite Setup       OpenBrowser    about:blank    ${BROWSER}    --headless
Suite Teardown    Guards Teardown
Test Setup        Fresh Page
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
The button wins over a plain text on a page with an SVG icon
    SetConfig               ShadowDOM    False
    ClickText               Save
    VerifyText              Save button clicked    timeout=3

The input button wins over a plain text with ShadowDOM on
    SetConfig               ShadowDOM    True
    ClickText               Send
    VerifyText              Send clicked    timeout=3

The button wins over a plain text with ShadowDOM on
    SetConfig               ShadowDOM    True
    ClickText               Save
    VerifyText              Save button clicked    timeout=3

*** Keywords ***
Fresh Page
    GoTo                    ${BASE_URI}/clickable_guards.html
    VerifyText              Nothing clicked

Guards Teardown
    ResetConfig             ShadowDOM
    CloseBrowser
