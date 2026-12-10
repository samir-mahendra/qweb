*** Settings ***
Documentation     The requests a page sends while it loads are counted by the wait.
...               The page asks for its defaults before the load event and draws its form again
...               when they arrive, about 1.5 s after it. A keyword that types right after the
...               load must wait for that request, or its text is gone with the first form.
...               Needs a browser with CDP (Chrome, Edge): there the request monitor is installed
...               when the document starts. Elsewhere it is installed by the first wait.
Library           Process
Library           QWeb
Suite Setup       Start Flask Server And Open Browser
Suite Teardown    Load Teardown
Test Timeout      1min
Force Tags        FLASK    PROBLEM_IN_FIREFOX    PROBLEM_IN_SAFARI

*** Variables ***
${BROWSER}    chrome
${PORT}       5010
${PAGE}       http://127.0.0.1:${PORT}/

*** Test Cases ***
Text typed right after GoTo is still there when the page has its data
    GoTo                    ${PAGE}
    TypeText                Subject    Review
    VerifyText              Defaults loaded
    VerifyInputValue        Subject    Review    timeout=3

Text typed right after OpenBrowser is still there when the page has its data
    OpenBrowser             ${PAGE}    ${BROWSER}    --headless
    TypeText                Subject    Review
    VerifyText              Defaults loaded
    VerifyInputValue        Subject    Review    timeout=3
    [Teardown]              CloseBrowser

The monitor is installed before the first script of the page
    GoTo                    ${PAGE}
    ExecuteJavascript       return window.monitorBeforeFirstScript    $BEFORE
    Should Be True          ${BEFORE}

*** Keywords ***
Start Flask Server And Open Browser
    ${handle}=    Start Process    flask    --app    xhr_load_app.py    run    --port    ${PORT}
    ...           cwd=${CURDIR}${/}..${/}..${/}resources${/}xhr_load
    Wait Until Keyword Succeeds    20x    0.5s
    ...           Evaluate    urllib.request.urlopen("http://127.0.0.1:${PORT}/ping").status
    Process Should Be Running    ${handle}    Flask server was not running
    OpenBrowser    about:blank    ${BROWSER}    --headless

Load Teardown
    Terminate All Processes
    CloseAllBrowsers
