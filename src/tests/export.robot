*** Settings ***
Documentation     Testi bibtex exporttaamiselle
Library     Process
Library     OperatingSystem
Test Setup        Remove File    src/references.bib
Test Teardown     Remove File    src/references.bib

*** Test Cases ***
Export viitteet bibtex-muodossa
    Create File    src/references.json    [{"type": "book", "key": "Matti17", "author": ["Meikäläinen, Matti"], "title": "Tähkäpää", "year": "2017", "tags": []}]
    Run Process    python    main.py    stdin=export\nlopeta    cwd=src
    ${content}=    Get File    src/references.bib
    Should Contain    ${content}    @
    Should Contain    ${content}    author =
    Should Contain    ${content}    year =

Export ilman viitteitä
    Create File    src/references.json    []
    Run Process    python    main.py    stdin=export\nlopeta    cwd=src
    File Should Not Exist    src/references.bib