*** Settings ***
Documentation     A checkbox input that the driver cannot click, with more than one label.
...               The input is one pixel under a box that is a label. A caption can be a second
...               label that cancels its click, and the text beside the box can be no label at all.
Library           QWeb
Suite Setup       Open Browser With Default Finders
Suite Teardown    Checkbox Labels Teardown
Test Setup        Fresh Page
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
The box is clicked when the caption cancels its click
    ClickCheckbox           Urgent           on
    VerifyText              Last change: urgent\=on
    VerifyCheckboxValue     Urgent           on
    ClickCheckbox           Urgent           off
    VerifyText              Last change: urgent\=off

The box is clicked when the text beside it is not a label
    ClickCheckbox           Follow up        on
    VerifyText              Last change: follow\=on
    VerifyCheckboxValue     Follow up        on

A state that changes a moment after the click is waited for
    ClickCheckbox           Slow box         on
    VerifyText              Last change: late\=on
    VerifyText              Changes of the slow one: 1
    VerifyCheckboxValue     Slow box         on

A plain checkbox works as before
    ClickCheckbox           Remember me      on
    VerifyText              Last change: plain\=on
    VerifyCheckboxValue     Remember me      on

*** Keywords ***
Open Browser With Default Finders
    # An earlier suite can leave CssSelectors off. Its value is put back at the end.
    ${before}=              SetConfig        CssSelectors    on
    Set Suite Variable      ${CSS_SELECTORS_BEFORE}          ${before}
    OpenBrowser             about:blank      ${BROWSER}      --headless

Checkbox Labels Teardown
    SetConfig               CssSelectors     ${CSS_SELECTORS_BEFORE}
    CloseBrowser

Fresh Page
    GoTo                    ${BASE_URI}/checkbox_labels.html
    VerifyText              Last change: (none)
