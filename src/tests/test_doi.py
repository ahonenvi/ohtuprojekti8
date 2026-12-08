import io
import json
import urllib.error
from unittest.mock import patch

import pytest

from doi import (
    DoiError,
    normalize_doi,
    parse_crossref,
    fetch_crossref,
)



def test_normalize_doi():
    assert normalize_doi("10.1145/2380552.2380613") == (
        "10.1145/2380552.2380613"
    )


def test_normalize_doi_url():
    assert normalize_doi(
        "https://doi.org/10.1145/2380552.2380613"
    ) == "10.1145/2380552.2380613"


def test_normalize_doi_acm_url():
    assert normalize_doi(
        "https://dl.acm.org/doi/10.1145/2380552.2380613"
    ) == "10.1145/2380552.2380613"


@pytest.mark.parametrize(
    "value",
    ["", "virheellinen", "10.123", "10.1234/", "10 1234/test"],
)
def test_normalize_invalid_doi(value):
    assert normalize_doi(value) is None



def test_parse_crossref_article():
    message = {
        "type": "journal-article",
        "author": [
            {"family": "Virtanen", "given": "Matti"}
        ],
        "title": ["Ohjelmistokehityksen perusteet"],
        "issued": {"date-parts": [[2024]]},
    }

    result = parse_crossref(message)

    assert result == {
        "type": "article",
        "author": ["Virtanen, Matti"],
        "title": "Ohjelmistokehityksen perusteet",
        "year": "2024",
    }


def test_parse_crossref_book():
    message = {
        "type": "book",
        "author": [
            {"family": "Martin", "given": "Robert"}
        ],
        "title": ["Clean Code"],
        "issued": {"date-parts": [[2008]]},
    }

    result = parse_crossref(message)

    assert result["type"] == "book"
    assert result["author"] == ["Martin, Robert"]
    assert result["title"] == "Clean Code"
    assert result["year"] == "2008"


def test_parse_crossref_inproceedings():
    message = {
        "type": "proceedings-article",
        "author": [
            {"family": "Virtanen", "given": "Matti"}
        ],
        "title": ["Programming Education"],
        "issued": {"date-parts": [[2022]]},
    }

    result = parse_crossref(message)

    assert result["type"] == "inproceedings"


def test_parse_crossref_missing_author():
    message = {
        "type": "journal-article",
        "author": [],
        "title": ["Test title"],
        "issued": {"date-parts": [[2024]]},
    }

    result = parse_crossref(message)

    assert result["author"] == [] # pylint: disable=use-implicit-booleaness-not-comparison


def test_parse_crossref_missing_title():
    message = {
        "type": "journal-article",
        "author": [
            {"family": "Virtanen", "given": "Matti"}
        ],
        "issued": {"date-parts": [[2024]]},
    }

    result = parse_crossref(message)

    assert result["title"] == ""


def test_parse_crossref_missing_year():
    message = {
        "type": "journal-article",
        "author": [
            {"family": "Virtanen", "given": "Matti"}
        ],
        "title": ["Test title"],
    }

    result = parse_crossref(message)

    assert result["year"] == ""


def test_parse_crossref_unsupported_type():
    message = {
        "type": "unknown-type",
        "author": [],
        "title": [],
    }

    with pytest.raises(DoiError):
        parse_crossref(message)



def test_fetch_crossref_success():
    response_data = {
        "message": {
            "type": "journal-article",
            "title": ["Test title"],
        }
    }

    response = io.BytesIO(json.dumps(response_data).encode("utf-8"))

    with patch("doi.urllib.request.urlopen", return_value=response):
        result = fetch_crossref("10.1234/test")

    assert result == response_data["message"]


def test_fetch_crossref_doi_not_found():
    error = urllib.error.HTTPError(
        "url", 404, "Not Found", {}, None
    )

    with patch("doi.urllib.request.urlopen", side_effect=error):
        with pytest.raises(DoiError, match="ei löytynyt"):
            fetch_crossref("10.1234/not-found")


def test_fetch_crossref_connection_error():
    error = urllib.error.URLError("Connection failed")

    with patch("doi.urllib.request.urlopen", side_effect=error):
        with pytest.raises(DoiError, match="Yhteyttä"):
            fetch_crossref("10.1234/test")


def test_fetch_crossref_invalid_json():
    response = io.BytesIO(b"invalid json")

    with patch("doi.urllib.request.urlopen", return_value=response):
        with pytest.raises(DoiError, match="virheellinen"):
            fetch_crossref("10.1234/test")


def test_fetch_crossref_http_server_error():
    error = urllib.error.HTTPError(
        "url", 500, "Internal Server Error", {}, None
    )

    with patch("doi.urllib.request.urlopen", side_effect=error):
        with pytest.raises(DoiError, match="HTTP 500"):
            fetch_crossref("10.1234/test")


def test_parse_crossref_author_without_family():
    message = {
        "type": "journal-article",
        "author": [
            {"given": "Matti"}
        ],
        "title": ["Test title"],
        "issued": {"date-parts": [[2024]]},
    }

    result = parse_crossref(message)

    assert result["author"] == ["Matti"]


def test_parse_crossref_author_without_given():
    message = {
        "type": "journal-article",
        "author": [
            {"family": "Virtanen"}
        ],
        "title": ["Test title"],
        "issued": {"date-parts": [[2024]]},
    }

    result = parse_crossref(message)

    assert result["author"] == ["Virtanen"]
