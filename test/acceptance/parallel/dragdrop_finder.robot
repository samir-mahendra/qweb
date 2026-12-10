*** Settings ***
Documentation     Which element DragDrop takes as its source.
...               The drag itself needs the real mouse, so these tests ask the finder that
...               DragDrop uses and do not drag.
Library           QWeb
Suite Setup       OpenBrowser    ${BASE_URI}/dragdrop_finder.html    ${BROWSER}    --headless
Suite Teardown    CloseBrowser
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
The element whose whole text is the locator wins over one that contains it
    Source Should Be        Owner          owner

A locator that is part of a text still finds that element
    Source Should Be        Alias          owner_alias

The whole text of the longer element finds it
    Source Should Be        Owner Alias    owner_alias

*** Keywords ***
Source Should Be
    [Arguments]             ${locator}    ${id}
    ${source}=              Evaluate    QWeb.internal.dragdrop.get_draggable_element($locator, 1, "1")
    ...                     modules=QWeb.internal.dragdrop
    ${found}=               Evaluate    $source.get_attribute("id")
    Should Be Equal         ${found}    ${id}
