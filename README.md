# ohtuprojekti8

## Projektin dokumentit

Testikattavuus: [![codecov](https://codecov.io/github/ahonenvi/ohtuprojekti8/graph/badge.svg?token=9OIL2WCRGM)](https://codecov.io/github/ahonenvi/ohtuprojekti8)
Backlog:[Google Sheets](https://docs.google.com/spreadsheets/d/1WEF7D19tYA4jiRd3K7fiMO6fH5h0ZEb97zJawraTAos/edit?gid=1#gid=1)
CI-palvelu :[Actions](https://github.com/ahonenvi/ohtuprojekti8/actions)

## Definition of done

1. User storyjen hyväksymiskriteerit täyttyvät
2. Testikattavuus on kohtuullinen
3. Asiakas pääsee näkemään koodin ja testien tilanteen CI-palvelusta
4. Koodin ylläpitäminen on hyvä: arkkitehtuuri, nimeäminen, koodityyli ja dokumentaatio ovat järkeviä 

## Asennus

Tarvitset uv komentorivityökalun. Lataa repositorio ja asenna riippuvuudet:

    git clone https://github.com/ahonenvi/ohtuprojekti8.git
    cd ohtuprojekti8
    uv sync

## Käynnistys

    uv run python src/main.py

Git Bashissa:

    winpty uv run python src/main.py

## Komennot

### lisaa

Lisää uuden viitteen. Ohjelma kysyy seuraavat tiedot:

- Viitteen tyyppi (book, article, inproceedings)
- Tekijä (muodossa "Sukunimi, Etunimi; Sukunimi, Etunimi")
- Otsikko
- Julkaisuvuosi

Jos jokin tieto puuttuu tai on virheellinen, ohjelma tulostaa virheilmoituksen
eikä tallenna viitettä. Ohjelma kysyy tietoa, kunnes vastaus on annettu hyväksytyssä muodossa,
minkä jälkeen käyttäjä pääsee jatkamaan tietojen syöttämistä.
Onnistuneen lisäyksen jälkeen ohjelma tulostaa "Viite lisätty".

Ohjelma luo viitteelle viiteavaimen automaattisesti: yhdellä tekijällä etunimi
ja vuoden kaksi viimeistä numeroa (esim. `Matti17`), usealla tekijällä
sukunimien alkukirjaimet ja vuoden kaksi viimeistä numeroa (esim. `MN20`).
Useampi tekijä erotetaan puolipisteellä (`Meikäläinen, Matti; Niinistö, Sauli`).
Jos avain on jo käytössä, perään lisätään kirjain (`Matti17a`).

### doi

Hakee viitteen tiedot DOI-tunnisteella Crossref-palvelusta ja tallentaa viitteen.
Voit antaa tunnisteen (`10.1145/2380552.2380613`) tai linkin (`https://doi.org/...`
tai ACM:n sivun osoite). Tuetut tyypit: kirja, lehtiartikkeli ja konferenssiartikkeli.
Haku vaatii internet-yhteyden.

### listaa

Tulostaa kaikki tallennetut viitteet, yksi viite per rivi muodossa:

    [viiteavain] Tekijä. Otsikko, vuosi

Jos viitteitä ei ole, ohjelma kertoo siitä. Komento ei muuta tallennettuja viitteitä.

### export

Lisää tallennetut viitteet BibTeX-muodossa `references.bib`-kansioon.

### lopeta

Sulkee ohjelman.

### hae

Hakee tagien avulla viitteitä. Ilmoittaa, jos haetulla tagilla ei löytynyt viitteitä. Jos tiettyä kriteeriä ei haluta käyttää, voi sen yli hypätä "enter"-näppäimellä. 

### Muokkaa

Muokkaa viitteen tietoja: Tekijä, Otsikko, vuosi, tagit. Tagit saa poistettua "-"-merkillä.

## Tallennus

Viitteet tallentuvat JSON-muodossa tiedostoon `references.json`, ja ne ladataan
automaattisesti, kun ohjelma käynnistetään. Aiemmin tallennetut viitteet säilyvät
siis uusien viitteiden lisäämisen ja ohjelman uudelleenkäynnistyksen jälkeen.

Tiedosto luodaan kansioon, josta ohjelma käynnistetään (yllä olevilla ohjeilla
`src`-kansioon). Käynnistä ohjelma aina samasta kansiosta, jotta se löytää
aiemmin tallennetut viitteet. Tiedosto on `.gitignore`ssa, eikä se kuulu repoon.

## Testit

    uv run pytest

Testit käyttävät väliaikaisia tiedostoja, eivätkä ne koske oikeaan `references.json`-tiedostoon.

## Sprint 3 hyväksymisehdot:
DOI-lisäys: https://github.com/ahonenvi/ohtuprojekti8/blob/main/src/tests/doi.robot

Hakeminen: https://github.com/ahonenvi/ohtuprojekti8/blob/main/src/tests/search.robot

## Testikattavuus

Kattavuus ja havainnot: [COVERAGE.md](COVERAGE.md). Raportin voi ajaa itse:

    uv run pytest --cov --cov-report=term-missing

## Lisenssi

Projekti on lisensoitu MIT-lisenssillä, katso [LICENSE](LICENSE).
