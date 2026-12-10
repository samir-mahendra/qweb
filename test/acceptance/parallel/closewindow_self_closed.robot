*** Settings ***
Documentation     CloseWindow when the current window has already closed itself.
...               The popup of window.html closes itself with window.close(). CloseWindow then has
...               nothing to close, and must not close the window that is left.
Library           QWeb
Suite Setup       OpenBrowser    about:blank    ${BROWSER}    --headless
Suite Teardown    CloseAllBrowsers
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
CloseWindow on an open popup closes it, as before
    GoTo                    ${BASE_URI}/window.html
    CloseOthers
    ClickText               Open
    SwitchWindow            NEW
    VerifyText              Popup-popup
    CloseWindow
    ${windows}=             ListWindows
    Length Should Be        ${windows}    1
    VerifyText              Liirum

CloseWindow after a popup closed itself leaves the main window open
    GoTo                    ${BASE_URI}/window.html
    CloseOthers
    ClickText               Open
    SwitchWindow            NEW
    VerifyText              Popup-popup
    ClickText               Close
    CloseWindow
    ${windows}=             ListWindows
    Length Should Be        ${windows}    1
    VerifyText              Liirum
