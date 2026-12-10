*** Settings ***
Documentation     Testi DOI hakemiselle ha 
Library     Process
Library     OperatingSystem
Test Setup        Remove File    references.json
Test Teardown     Remove File    references.json

*** Variables ***
${RUNNER}    import subprocess,sys; p=subprocess.run([sys.executable,'main.py'],input='doi\\n10.23982/vir.23571\\nkyllä\\nlopeta\\n',text=True,capture_output=True); print(p.stdout); print(p.stderr)
${DECLINE_RUNNER}    import subprocess,sys; p=subprocess.run([sys.executable,'main.py'],input='doi\\n10.1038/nature12373\\nei\\nlopeta\\n',text=True,capture_output=True); print(p.stdout); print(p.stderr)
${UNKNOWN_RUNNER}    import subprocess,sys; p=subprocess.run([sys.executable,'main.py'],input='doi\\n10.1234/nonexistent\\nlopeta\\n',text=True,capture_output=True); print(p.stdout); print(p.stderr)

*** Test Cases ***
Virheellinen DOI syntaksi ei tallenneta
    Create file    references.json    []
    ${result}=    Run Process    python    main.py    stdin=doi\ninvalid-doi\nlopeta    cwd=.
    Should Contain    ${result.stdout}    DOI-tunniste on virheellinen
    Should Not Contain    ${result.stdout}    Tallennetaanko viite?

Oikea DOI voidaan tallentaa
    Create file    references.json    []
    ${result}=    Run Process    python    -c    ${RUNNER}    cwd=.
    Should Contain    ${result.stdout}    Haetut viitetiedot:
    Should Contain    ${result.stdout}    Tallennetaanko viite?
    Should Contain    ${result.stdout}    Viite lisätty, viiteavain:

Oikea DOI voidaan hylätä
    Create file    references.json    []
    ${result}=    Run Process    python    -c    ${DECLINE_RUNNER}    cwd=.
    Should Contain    ${result.stdout}    Haetut viitetiedot:
    Should Contain    ${result.stdout}    Tallennetaanko viite?
    Should Contain    ${result.stdout}    Viitettä ei tallennettu.
    Should Not Contain    ${result.stdout}    Viite lisätty, viiteavain:

Tuntematon DOI ei tallenneta
    Create file    references.json    []
    ${result}=    Run Process    python    -c    ${UNKNOWN_RUNNER}    cwd=.
    Should Contain    ${result.stdout}    DOI-tunnistetta ei löytynyt
    Should Contain    ${result.stdout}    Viitettä ei tallennettu
    Should Not Contain    ${result.stdout}    Tallennetaanko viite?