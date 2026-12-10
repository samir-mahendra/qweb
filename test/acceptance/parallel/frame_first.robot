*** Settings ***
Documentation     A search through the frames of a page as the first search of a run.
...               FrameTimeout is stored as a time string ("10s" by default, or what SetConfig
...               was given). The search through child frames added it to a number. The keyword
...               decorator writes a float there before most searches, so this only showed when
...               a keyword without the decorator searched first: UseFrame on a frame that is
...               inside another frame. ResetConfig puts the stored string back before each test.
Library           QWeb
Suite Setup       OpenBrowser    ${BASE_URI}/frame_first.html    ${BROWSER}    --headless
Suite Teardown    CloseBrowser
Test Setup        ResetConfig
Test Teardown     UsePage
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
UseFrame on a nested frame with the default FrameTimeout
    UseFrame                //iframe[@id\="leaf"]
    Current Frame Should Hold The Leaf Field

UseFrame on a nested frame after SetConfig FrameTimeout
    SetConfig               FrameTimeout    5s
    UseFrame                //iframe[@id\="leaf"]
    Current Frame Should Hold The Leaf Field

UseFrame on a frame that is nowhere fails as not found
    SetConfig               FrameTimeout    2s
    Run Keyword And Expect Error    QWebElementNotFoundError*
    ...                     UseFrame    //iframe[@id\="no-such-frame"]

*** Keywords ***
Current Frame Should Hold The Leaf Field
    ExecuteJavascript       return document.querySelectorAll("input").length    $INPUTS
    Should Be Equal As Integers    ${INPUTS}    1
