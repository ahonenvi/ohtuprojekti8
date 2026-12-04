import json
import re
import urllib.error
import urllib.parse
import urllib.request


API_URL = "https://api.crossref.org/works/"
DOI_PATTERN = re.compile(r"10\.\d{4,9}/\S+")

TYPE_MAP = {
    "journal-article": "article",
    "proceedings-article": "inproceedings",
    "book": "book",
}


class DoiError(Exception):
    """Virhe DOI-haussa. Viesti on käyttäjälle näytettävä."""


def normalize_doi(text):
    """Palauttaa DOI-tunnisteen (esim. 10.1145/2380552.2380613) tai None, jos muoto on virheellinen.

    Hyväksyy myös linkit (https://doi.org/..., https://dl.acm.org/doi/...) ja etuliitteen 'doi:'.
    """
    text = text.strip()

    if not text or " " in text:
        return None

    match = DOI_PATTERN.search(text)
    if match is None:
        return None

    return match.group(0).rstrip(".,;")


def fetch_crossref(doi):
    """Hakee viitteen tiedot Crossrefista ja palauttaa vastauksen 'message'-osan."""
    url = API_URL + urllib.parse.quote(doi)
    request = urllib.request.Request(
        url, headers={"User-Agent": "ohtuprojekti8 (viitteidenhallinta)"}
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.load(response)["message"]
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise DoiError("DOI-tunnistetta ei löytynyt") from error
        raise DoiError(f"Haku epäonnistui (HTTP {error.code})") from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise DoiError("Yhteyttä palveluun ei saatu") from error
    except (json.JSONDecodeError, KeyError) as error:
        raise DoiError("Palvelun vastaus oli virheellinen") from error


def parse_crossref(message):
    """Muuttaa Crossrefin vastauksen viitteeksi (type, author, title, year)."""
    ref_type = TYPE_MAP.get(message.get("type"))
    if ref_type is None:
        raise DoiError(f"Julkaisutyyppiä '{message.get('type')}' ei tueta")

    authors = []
    for person in message.get("author", []):
        family = person.get("family", "").strip()
        given = person.get("given", "").strip()
        if family and given:
            authors.append(f"{family}, {given}")
        elif family or given:
            authors.append(family or given)

    titles = message.get("title") or []
    title = titles[0].strip() if titles else ""

    year = ""
    for field in ("issued", "published-print", "published-online"):
        date_parts = message.get(field, {}).get("date-parts") or [[]]
        if date_parts[0] and date_parts[0][0]:
            year = str(date_parts[0][0])
            break

    return {"type": ref_type, "author": authors, "title": title, "year": year}
