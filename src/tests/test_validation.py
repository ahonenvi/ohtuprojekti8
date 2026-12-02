import pytest
from validation import (
    validate_reference,
    validate_type,
    validate_authors,
    validate_title,
    validate_year,
)


def test_valid_reference():
    reference = {
        "type": "book",
        "author": ["Meikäläinen, Maija"],
        "title": "Kolme muskettisoturia",
        "year": "2009",
    }

    assert validate_reference(reference) == []


@pytest.mark.parametrize("year", ["09", "200", "20099", "20a9", ""])
def test_invalid_year(year):
    reference = {
        "type": "book",
        "author": ["Meikäläinen, Maija"],
        "title": "Kolme muskettisoturia",
        "year": year,
    }

    errors = validate_reference(reference)

    assert len(errors) > 0


def test_missing_author():
    reference = {"type": "book", "author": [], "title": "Kolme muskettisoturia", "year": "2009"}

    errors = validate_reference(reference)

    assert len(errors) > 0


def test_tekijat_erotettu_pilkulla_puolipisteen_sijaan():
    reference = {
        "type": "book",
        "author": ["Matti, Meikäläinen, Anssi, Kela"],
        "title": "Kolme muskettisoturia",
        "year": "2009",
    }

    errors = validate_reference(reference)

    assert len(errors) == 1


def test_missing_title():
    reference = {"type": "book", "author": ["Meikäläinen, Maija"], "title": "", "year": "2009"}

    errors = validate_reference(reference)

    assert len(errors) > 0


def test_tuntematon_tyyppi_antaa_virheen():
    reference = {
        "type": "kirja",
        "author": ["Meikäläinen, Maija"],
        "title": "Kolme muskettisoturia",
        "year": "2009",
    }

    errors = validate_reference(reference)

    assert "Viitetyyppi on virheellinen (book, article tai inproceedings)" in errors


def test_sallitut_tyypit_hyvaksytaan():
    for ref_type in ("book", "article", "inproceedings"):
        reference = {
            "type": ref_type,
            "author": ["Meikäläinen, Maija"],
            "title": "Otsikko",
            "year": "2009",
        }

        assert validate_reference(reference) == []


def test_validate_year_virheilmoitus():
    assert validate_year("20a9") == ["Julkaisuvuoden pitää olla nelinumeroinen"]


def test_validate_year_kelvollinen():
    assert not validate_year("2009")


def test_validate_title_tyhja():
    assert validate_title("   ") == ["Otsikko puuttuu"]


def test_validate_title_kelvollinen():
    assert not validate_title("Liisa Ihmemaassa")


def test_validate_authors_tyhja_lista():
    assert validate_authors([]) == ["Tekijä puuttuu"]


def test_validate_authors_pilkku_puuttuu():
    errors = validate_authors(["Maija Meikäläinen"])

    assert len(errors) == 1
    assert "Maija Meikäläinen" in errors[0]


def test_validate_authors_kelvollinen():
    assert not validate_authors(["Meikäläinen, Maija", "Ankka, Aku"])


def test_validate_type_tuntematon():
    assert validate_type("kirja") == [
        "Viitetyyppi on virheellinen (book, article tai inproceedings)"
    ]


def test_validate_type_kelvollinen():
    assert not validate_type("book")
