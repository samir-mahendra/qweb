*** Settings ***
Documentation     ScrollTo with a locator text that is inside a shadow root.
...               The scroll container is found by a climb from that text. When the container is
...               outside the shadow root, the climb has to go from the shadow root to its host.
Library           QWeb
Suite Setup       Open Browser With Shadow DOM
Suite Teardown    Scroll Shadow Teardown
Test Setup        GoTo    ${BASE_URI}/scroll_shadow.html
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
The scroll container is outside the shadow root
    VerifyNoText            Outer row 70      timeout=1
    ScrollTo                Outer row 70      Outer row 1    timeout=20
    VerifyText              Outer row 70

The scroll container is inside the shadow root
    VerifyNoText            Inner row 70      timeout=1
    ScrollTo                Inner row 70      Inner row 1    timeout=20
    VerifyText              Inner row 70

*** Keywords ***
Open Browser With Shadow DOM
    SetConfig               ShadowDOM         True
    OpenBrowser             about:blank       ${BROWSER}     --headless

Scroll Shadow Teardown
    SetConfig               ShadowDOM         False
    CloseBrowser
