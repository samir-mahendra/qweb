*** Settings ***
Documentation     UseFrame with a number switches to that frame of the page, counted from 1.
Library           QWeb
Suite Setup       OpenBrowser    about:blank    ${BROWSER}    --headless
Suite Teardown    CloseBrowser
Test Setup        GoTo    ${BASE_URI}/useframe_index.html
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
The first frame by its number
    UseFrame                1
    Current Document Should Be    first

The second frame by its number
    UseFrame                2
    Current Document Should Be    second

A number past the last frame is an error
    Run Keyword And Expect Error    NoSuchFrameException: *No frame at index 3 (2 frame(s) on the page)*
    ...                     UseFrame    3

Zero is an error
    Run Keyword And Expect Error    NoSuchFrameException: *No frame at index 0 (2 frame(s) on the page)*
    ...                     UseFrame    0

A frame by xpath, as before
    UseFrame                //iframe[@id\="b"]
    Current Document Should Be    second

*** Keywords ***
Current Document Should Be
    [Arguments]             ${id}
    ExecuteJavascript       return document.body.id    $WHERE
    Should Be Equal         ${WHERE}    ${id}
