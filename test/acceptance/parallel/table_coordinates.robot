*** Settings ***
Documentation     Table coordinates in TypeText, ClickCheckbox and DropDown.
...               partial_match decides whether "c?Name" is the header "Name" or the first header
...               that contains "Name". ClickCell passes it to the lookup. The other three
...               keywords dropped it, so the same coordinates named another cell in them.
Library           QWeb
Suite Setup       OpenBrowser    about:blank    ${BROWSER}    --headless
Suite Teardown    CloseBrowser
Test Setup        Fresh Table
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
TypeText with an exact header
    TypeText                r2/c?Name    Pat    partial_match=False
    Values Should Be        name=Pat    fullname=

ClickCheckbox with an exact header
    ClickCheckbox           r2/c?Active    on    partial_match=False
    Checked Should Be       active=${TRUE}    notactive=${FALSE}

DropDown with an exact header
    DropDown                r2/c?Type    B    partial_match=False
    Values Should Be        type=B    subtype=A

TypeText with the default takes the first header that contains the text, as before
    TypeText                r2/c?Name    Pat
    Values Should Be        fullname=Pat    name=

*** Keywords ***
Fresh Table
    GoTo                    ${BASE_URI}/table_coordinates.html
    UseTable                People

Values Should Be
    [Arguments]             &{expected}
    FOR    ${id}    ${value}    IN    &{expected}
        ExecuteJavascript       return document.getElementById("${id}").value    $ACTUAL
        Should Be Equal         ${ACTUAL}    ${value}    the value of #${id}
    END

Checked Should Be
    [Arguments]             &{expected}
    FOR    ${id}    ${value}    IN    &{expected}
        ExecuteJavascript       return document.getElementById("${id}").checked    $ACTUAL
        Should Be Equal         ${ACTUAL}    ${value}    the state of #${id}
    END
