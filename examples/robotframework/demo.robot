*** Settings ***
Documentation     DeathByCaptcha + Robot Framework demo.
...               The image case needs no browser; the reCAPTCHA case
...               walks the five steps with SeleniumLibrary.
Library           DeathByCaptcha.py
Library           SeleniumLibrary
# SeleniumLibrary logs the JavaScript arguments at INFO, and the
# argument here is the token: keep the suite at WARN, the same way the
# other examples of this family keep their drivers out of the log
Suite Setup       Set Log Level    WARN

*** Variables ***
${DEMO_URL}       https://www.google.com/recaptcha/api2/demo
${IMAGE}          ${CURDIR}/../images/normal.jpg

*** Test Cases ***
Solves An Image CAPTCHA Without A Browser
    [Documentation]    Upload the fixture, get the text back, type it.
    ${text}=    Solve Image    ${IMAGE}
    Should Not Be Empty    ${text}

Solves And Injects A reCAPTCHA v2 Token
    [Documentation]    Launch, detect, solve, inject, submit: the same
    ...               five steps as the other examples of this family.
    # headlesschrome adds --headless=new; the two flags below are what
    # a CI container needs (see the README for the sandbox note)
    Open Browser    ${DEMO_URL}    browser=headlesschrome    options=add_argument('--no-sandbox');add_argument('--disable-dev-shm-usage')
    ${sitekey}=    Get Element Attribute    css:#recaptcha-demo    data-sitekey
    Should Not Be Empty    ${sitekey}
    ${token}=    Solve Recaptcha V2    ${sitekey}    ${DEMO_URL}
    Should Not Be Empty    ${token}
    Execute Javascript    ${CURDIR}/inject.js    ARGUMENTS    ${token}
    Click Element    css:#recaptcha-demo-submit
    Wait Until Element Is Visible    css:.recaptcha-success    timeout=30s
    Element Should Contain    css:.recaptcha-success    Verification
    [Teardown]    Close Browser
