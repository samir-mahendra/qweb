*** Settings ***
Documentation     TypeText on a field whose component writes its own copy of the value back when the
...               field takes the focus. The copy follows only change events, so after the script
...               clear it still held the old value, the field got it back when send_keys focused
...               it, and the typed text landed after it ("12 Dec 202513 Dec 2025").
Library           QWeb
Suite Setup       OpenBrowser    about:blank    ${BROWSER}    --headless
Suite Teardown    CloseBrowser
Test Setup        GoTo    ${BASE_URI}/change_model_input.html
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
A value the component restores on focus is replaced, not appended to
    TypeText                    Close Date                  13 Dec 2025
    VerifyInputValue            Close Date                  13 Dec 2025
    VerifyText                  closedate\=[13 Dec 2025]

Typing the same field twice keeps only the last value
    TypeText                    Close Date                  13 Dec 2025
    TypeText                    Close Date                  14 Dec 2025
    VerifyInputValue            Close Date                  14 Dec 2025
    VerifyText                  closedate\=[14 Dec 2025]

An empty field of the same component is typed into as before
    TypeText                    Next Step                   Initial call
    VerifyInputValue            Next Step                   Initial call
    VerifyText                  nextstep\=[Initial call]

Typing an empty string clears the field and its model
    TypeText                    Close Date                  ${EMPTY}
    VerifyInputValue            Close Date                  ${EMPTY}
    VerifyText                  closedate\=[]

A shadow-tree field restored just after focus is replaced, not appended to
    [Documentation]             send_keys blurs and focuses a field inside a shadow tree every time, and the
    ...                         component writes its copy back a moment later.
    [Setup]                     Open With Shadow DOM
    TypeText                    Start Date                  13 Dec 2025
    VerifyInputValue            Start Date                  13 Dec 2025
    VerifyText                  startdate\=[13 Dec 2025]
    [Teardown]                  SetConfig                   ShadowDOM                   False

Typing the same shadow-tree field twice keeps only the last value
    [Setup]                     Open With Shadow DOM
    TypeText                    Start Date                  13 Dec 2025
    TypeText                    Start Date                  14 Dec 2025
    VerifyInputValue            Start Date                  14 Dec 2025
    VerifyText                  startdate\=[14 Dec 2025]
    [Teardown]                  SetConfig                   ShadowDOM                   False

Typing an empty string clears the shadow-tree field and its model
    [Setup]                     Open With Shadow DOM
    TypeText                    Start Date                  ${EMPTY}
    VerifyInputValue            Start Date                  ${EMPTY}
    VerifyText                  startdate\=[]
    [Teardown]                  SetConfig                   ShadowDOM                   False

Typing a restored field does not commit the empty value on the way
    [Documentation]             The page blanks the time when the date is committed empty, so the clear
    ...                         before the typed text must not commit it.
    [Setup]                     Open With Shadow DOM
    TypeText                    Due Date                    13 Dec 2025
    VerifyInputValue            Due Date                    13 Dec 2025
    VerifyText                  duedate\=[13 Dec 2025]
    VerifyInputValue            Due Time                    10:00 AM
    [Teardown]                  SetConfig                   ShadowDOM                   False

Typing an empty string into a restored field still commits it
    [Setup]                     Open With Shadow DOM
    TypeText                    Due Date                    ${EMPTY}
    VerifyInputValue            Due Date                    ${EMPTY}
    VerifyText                  duedate\=[]
    VerifyInputValue            Due Time                    ${EMPTY}
    [Teardown]                  SetConfig                   ShadowDOM                   False

A shadow-tree field that takes its value back on blur is replaced
    [Documentation]             The component shows nothing wrong at the first focus. The old value is back
    ...                         after the blur that send_keys makes, so the text must not go through send_keys.
    [Setup]                     Open With Shadow DOM
    TypeText                    Event Date                  13 Dec 2025
    VerifyInputValue            Event Date                  13 Dec 2025
    VerifyText                  eventdate\=[13 Dec 2025]
    VerifyInputValue            Event Time                  10:00 AM
    [Teardown]                  SetConfig                   ShadowDOM                   False

The same field with ClickToFocus on
    [Setup]                     Open With Shadow DOM
    SetConfig                   ClickToFocus                True
    TypeText                    Event Date                  13 Dec 2025
    TypeText                    Event Date                  14 Dec 2025
    VerifyInputValue            Event Date                  14 Dec 2025
    VerifyText                  eventdate\=[14 Dec 2025]
    VerifyInputValue            Event Time                  10:00 AM
    [Teardown]                  Run Keywords                SetConfig                   ClickToFocus                False
    ...                         AND                         SetConfig                   ShadowDOM                   False

A plain pre-filled input is replaced
    TypeText                    Plain Field                 new plain value
    VerifyInputValue            Plain Field                 new plain value

*** Keywords ***
Open With Shadow DOM
    SetConfig                   ShadowDOM                   True
    GoTo                        ${BASE_URI}/change_model_input.html
