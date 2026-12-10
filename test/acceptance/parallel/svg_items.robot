*** Settings ***
Documentation     SVG elements as items.
...               The tag name of an SVG element is lower case, so with ShadowDOM on the item
...               search never matched one. An SVG element has no click() method, so the script
...               click that replaces a refused click threw on it.
Library           QWeb
Suite Setup       OpenBrowser    about:blank    ${BROWSER}    --headless
Suite Teardown    Svg Teardown
Test Setup        Fresh Page
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
An svg inside a shadow root is found by its label
    SetConfig               ShadowDOM    True
    ClickItem               Refresh    timeout=3
    VerifyText              Refresh clicked    timeout=3

A shape is found with its tag when ShadowDOM is on
    SetConfig               ShadowDOM    True
    ClickItem               March    tag=rect    timeout=3
    VerifyText              March clicked    timeout=3

A shape is found without its tag
    SetConfig               ShadowDOM    False
    ClickItem               March    timeout=3
    VerifyText              March clicked    timeout=3

A shape is found without its tag when ShadowDOM is on
    SetConfig               ShadowDOM    True
    ClickItem               February    timeout=3
    VerifyText              February clicked    timeout=3

A covered svg is clicked by script
    SetConfig               ShadowDOM    False
    ClickItem               Close    timeout=3
    VerifyText              Close clicked    timeout=3

*** Keywords ***
Fresh Page
    GoTo                    ${BASE_URI}/svg_items.html
    VerifyText              Nothing clicked

Svg Teardown
    ResetConfig             ShadowDOM
    CloseBrowser
