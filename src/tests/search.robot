*** Settings ***
Documentation     Testi hakemiselle
Library     Process
Library     OperatingSystem
Test Setup        Create Search Fixture
Test Teardown     Remove File    references.json

*** Test Cases ***


Haku tekijän nimellä
    ${code}=    Set Variable    import subprocess; p=subprocess.run(['python','main.py'],input='hae\\n\\nmeikäläinen\\n\\n\\nlopeta\\n',text=True,capture_output=True); print(p.stdout)
    ${result}=    Run Process    python    -c    ${code}    cwd=.
    Should Contain    ${result.stdout}    Matti26

Haku vuodella
    ${code}=    Set Variable    import subprocess; p=subprocess.run(['python','main.py'],input='hae\\n\\n\\n\\n2026\\nlopeta\\n',text=True,capture_output=True); print(p.stdout)
    ${result}=    Run Process    python    -c    ${code}    cwd=.
    Should Contain    ${result.stdout}    Matti26

Haku kirjan nimellä
    ${code}=    Set Variable    import subprocess; p=subprocess.run(['python','main.py'],input='hae\\n\\n\\naapinen\\n\\nlopeta\\n',text=True,capture_output=True); print(p.stdout)
    ${result}=    Run Process    python    -c    ${code}    cwd=.
    Should Contain    ${result.stdout}    Matti26

Haku usealla eri hakuehdolla
    ${code}=    Set Variable    import subprocess; p=subprocess.run(['python','main.py'],input='hae\\nkoulu\\nmeikäläinen\\nAapinen\\n2026\\nlopeta\\n',text=True,capture_output=True); print(p.stdout)
    ${result}=    Run Process    python    -c    ${code}    cwd=.
    Should Contain    ${result.stdout}    Matti26

Haku ilman hakuehtoa
    ${code}=    Set Variable    import subprocess; p=subprocess.run(['python','main.py'],input='hae\\n\\n\\n\\n\\nlopeta\\n',text=True,capture_output=True); print(p.stdout)
    ${result}=    Run Process    python    -c    ${code}    cwd.
    Should Contain     ${result.stdout}    Anna vähintään yksi hakuehto.

Haku näyttää kaikki sopivat viitteet jos enemmän kuin yksi
    Create File    references.json    [{"type":"book","key":"Matti17","author":["Meikäläinen, Matti"],"title":"Aapinen","year":"2000","tags":["fantasia"]},{"type":"book","key":"Kala18","author":["Kuha, Kala"],"title":"Kalakirja","year":"2018","tags":["fantasia"]}]
    ${code}=    Set Variable    import subprocess; p=subprocess.run(['python','main.py'],input='hae\\nfantasia\\n\\n\\n\\nlopeta\\n',text=True,capture_output=True); print(p.stdout)
    ${result}=    Run Process    python    -c    ${code}    cwd=.
    Should Contain    ${result.stdout}    Matti17
    Should Contain    ${result.stdout}    Kala18
    Should Contain    ${result.stdout}    Löytyi 2 viitettä:

Ristiriitaiset hakuehdot ei näytä viitettä
    ${code}=    Set Variable    import subprocess; p=subprocess.run(['python','main.py'],input='hae\\n\\nmeikäläinen\\n\\n1234\\nlopeta\\n',text=True,capture_output=True); print(p.stdout)
    ${result}=    Run Process    python    -c    ${code}    cwd.
    Should Contain    ${result.stdout}    Hakuehdoilla ei löytynyt viitteitä.
    Should Not Contain    ${result.stdout}    Löytyi 1 viitettä:

*** Keywords ***
Create Search Fixture
    Run Keyword And Ignore Error    Remove File    references.json
    Create File    references.json    [{"type":"book","key":"Matti26","author":["Meikäläinen, Matti"],"title":"Aapinen","year":"2026","tags":["koulu"]},{"type":"book","key":"Matti20","author":["Meikäläinen, Matti"],"title":"Raamattu 2","year":"2000","tags":["uskonto"]}]