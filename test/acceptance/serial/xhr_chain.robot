*** Settings ***
Documentation     The first keyword after a load, on a page that builds itself with a chain of
...               requests (15 requests, about 1.5 s, the first one sent before the load event).
...               The page draws its form again when the last answer is in, so text typed
...               before that is gone. The monitor is installed by the first wait, after the
...               first request has started, so that wait must go on looking for requests.
Library           Process
Library           QWeb
Suite Setup       Start Flask Server And Open Browser
Suite Teardown    Chain Teardown
Test Timeout      1min
Force Tags        FLASK

*** Variables ***
${BROWSER}    chrome
${PORT}       5013
${PAGE}       http://127.0.0.1:${PORT}/

*** Test Cases ***
Text typed by the first keyword after GoTo is still there
    GoTo                    ${PAGE}
    TypeText                Subject    Review
    VerifyText              Defaults loaded
    VerifyInputValue        Subject    Review    timeout=3

Text typed by the second keyword, after a verify of the field, is still there
    GoTo                    ${PAGE}
    VerifyInputElement      Subject
    TypeText                Subject    Review
    VerifyText              Defaults loaded
    VerifyInputValue        Subject    Review    timeout=3

*** Keywords ***
Start Flask Server And Open Browser
    ${handle}=    Start Process    flask    --app    xhr_chain_app.py    run    --port    ${PORT}
    ...           cwd=${CURDIR}${/}..${/}..${/}resources${/}xhr_chain
    Wait Until Keyword Succeeds    20x    0.5s
    ...           Evaluate    urllib.request.urlopen("http://127.0.0.1:${PORT}/ping").status
    Process Should Be Running    ${handle}    Flask server was not running
    OpenBrowser    about:blank    ${BROWSER}    --headless

Chain Teardown
    Terminate All Processes
    CloseAllBrowsers
