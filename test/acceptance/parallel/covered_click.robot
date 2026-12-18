*** Settings ***
Documentation     A click the driver refuses because another element covers the target.
...               QWeb then clicks by script, which reaches the target although a user could not.
...               The log must say so and name the covering element.
...               Not on Safari: there QWeb always clicks by script, so the driver refuses nothing.
Library           QWeb
Suite Setup       OpenBrowser    about:blank    ${BROWSER}    --headless
Suite Teardown    CloseBrowser
Test Setup        Fresh Page And Collected Warnings
Test Teardown     Stop Collecting Warnings
Test Timeout      60 seconds

*** Variables ***
${BROWSER}    chrome

*** Test Cases ***
A covered button is clicked by script and the warning names the cover
    [Tags]                  PROBLEM_IN_SAFARI
    ClickText               Save
    VerifyText              Saved
    Should Contain          ${WARNINGS}[0]    <div id="cover" class="glass">
    Should Contain          ${WARNINGS}[0]    Using a script click instead

With the script click off the warning says that no click was made
    [Tags]                  PROBLEM_IN_SAFARI
    ClickText               Save    js_click=False
    VerifyText              Nothing clicked
    Should Contain          ${WARNINGS}[0]    <div id="cover" class="glass">
    Should Contain          ${WARNINGS}[0]    No click was made

A button that is not covered gives no warning
    ClickText               Plain
    VerifyText              Plain clicked
    Should Be Empty         ${WARNINGS}

*** Keywords ***
Fresh Page And Collected Warnings
    GoTo                    ${BASE_URI}/covered_click.html
    VerifyText              Nothing clicked
    # robot.api.logger.warn is replaced by a list's append for the length of the test
    ${WARNINGS}=            Evaluate    []
    ${LOGGER}=              Evaluate    robot.api.logger    modules=robot.api
    ${WARN}=                Evaluate    $LOGGER.warn
    Evaluate                setattr($LOGGER, "warn", $WARNINGS.append)
    Set Test Variable       ${WARNINGS}
    Set Test Variable       ${LOGGER}
    Set Test Variable       ${WARN}

Stop Collecting Warnings
    Evaluate                setattr($LOGGER, "warn", $WARN)
