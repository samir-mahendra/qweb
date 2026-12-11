*** Settings ***
Documentation     The wait after a click whose request starts a moment later.
...               "Open list B" closes its menu at once, asks for the list 150 ms after the click
...               and draws it when the answer arrives. The next keyword must wait for that
...               request, or it clicks the "New" button of the list that is about to go.
Library           Process
Library           QWeb
Suite Setup       Start Flask Server And Open Browser
Suite Teardown    Click Teardown
Test Setup        Fresh Page
Test Timeout      1min
Force Tags        FLASK

*** Variables ***
${BROWSER}    chrome
${PORT}       5011
${PAGE}       http://127.0.0.1:${PORT}/

*** Test Cases ***
The keyword after the click meets the list the click asked for
    ClickText               Open list B
    ClickText               New
    VerifyText              New opened from List B    timeout=3

A click that asks for nothing costs the next keyword little
    ${start}=               Evaluate    time.time()
    ClickText               Nothing
    VerifyText              List A
    ${took}=                Evaluate    round(time.time() - ${start}, 2)
    Should Be True          ${took} < 1.5    a click that asks for nothing, then a verify, took ${took}s

The click that focuses a field for typing starts no wait
    [Teardown]              SetConfig    ClickToFocus    False
    SetConfig               ClickToFocus    True
    TypeText                Note    one
    ExecuteJavascript       return window.__xhrMon.lastPointerTs > 0 && window.__xhrMon.focusClickTs === window.__xhrMon.lastPointerTs    $FOCUS_ONLY
    Should Be True          ${FOCUS_ONLY}    the focus click of TypeText still counts as an action
    ${start}=               Evaluate    time.time()
    TypeText                Note    two
    TypeText                Note    three
    TypeText                Note    four
    ${took}=                Evaluate    round(time.time() - ${start}, 2)
    Should Be True          ${took} < 0.6    three typing keywords, each after a focus click, took ${took}s
    VerifyInputValue        Note    four

A click on the same field is still an action
    ClickText               Note
    ExecuteJavascript       return window.__xhrMon.focusClickTs !== window.__xhrMon.lastPointerTs    $COUNTS
    Should Be True          ${COUNTS}    a click keyword on a field was taken for a focus click

*** Keywords ***
Start Flask Server And Open Browser
    ${handle}=    Start Process    flask    --app    xhr_click_app.py    run    --port    ${PORT}
    ...           cwd=${CURDIR}${/}..${/}..${/}resources${/}xhr_click
    Wait Until Keyword Succeeds    20x    0.5s
    ...           Evaluate    urllib.request.urlopen("http://127.0.0.1:${PORT}/ping").status
    Process Should Be Running    ${handle}    Flask server was not running
    OpenBrowser    about:blank    ${BROWSER}    --headless

Fresh Page
    GoTo                    ${PAGE}
    VerifyText              List A

Click Teardown
    Terminate All Processes
    CloseBrowser
