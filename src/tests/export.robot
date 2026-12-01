*** Settings ***
Documentation     Testi bibtex exporttaamiselle
Library     Process
Library     OperatingSystem
Test Setup       Remove File    references.bib
Test Teardown    Remove File    references.bib

*** Test Cases ***
Export viitteet bibtex-muodossa
    Run Process    python    main.py    stdin=export\nlopeta    cwd=src
    File Should Exist    src/references.bib
    ${content}=    Get File    src/references.bib
    Should Contain    ${content}    @
    Should Contain    ${content}    author =
    Should Contain    ${content}    year =

Export ilman viitteitä
    Create File    references.json    []
    Run Process    python    main.py    stdin=export\nlopeta    cwd=src
    File Should Exist    src/references.bib
    File Should Not Exist    references.bib