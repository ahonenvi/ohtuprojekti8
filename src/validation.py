
import re

ALLOWED_TYPES = ("book", "article", "inproceedings")


def validate_type(value):
    """Palauttaa virhelistan viitetyypille."""
    if value.strip() not in ALLOWED_TYPES:
        return ["Viitetyyppi on virheellinen (book, article tai inproceedings)"]
    return []


def validate_authors(authors):
    """Palauttaa virhelistan tekijälistalle."""
    errors = []

    if not authors:
        errors.append("Tekijä puuttuu")

    for author in authors:
        if author.count(",") != 1:
            errors.append(
                f"Tekijän '{author}' muoto on virheellinen (Sukunimi, Etunimi). "
                "Erota useampi tekijä puolipisteellä."
            )

    return errors


def validate_title(value):
    """Palauttaa virhelistan otsikolle."""
    if not value.strip():
        return ["Otsikko puuttuu"]
    return []


def validate_year(value):
    """Palauttaa virhelistan julkaisuvuodelle."""
    if not re.fullmatch(r"\d{4}", value):
        return ["Julkaisuvuoden pitää olla nelinumeroinen"]
    return []


def validate_reference(reference):
    """Tarkistaa viitteen pakolliset tiedot."""
    return (
        validate_type(reference.get("type", ""))
        + validate_authors(reference.get("author", []))
        
        + validate_title(reference.get("title", ""))
        + validate_year(reference.get("year", ""))
        + validate_tags(reference.get("tags", []))
    )


def validate_tags(tags):
    """Tarkistaa tagilistan."""
    if not isinstance(tags, list):
        return ["Tagien muoto on virheellinen"]

    if any(not isinstance(tag, str) or not tag.strip() for tag in tags):
        return ["Tagit eivät saa olla tyhjiä"]

    return []
