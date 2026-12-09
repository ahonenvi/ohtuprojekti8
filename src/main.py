from storage import load_references, save_references
from keys import generate_key
from export import export_bibtex
from validation import (validate_reference,
    validate_type,
    validate_authors,
    validate_title,
    validate_year,
    validate_tags,
)

from doi import DoiError, fetch_crossref, normalize_doi, parse_crossref

DEFAULT_FILE = "references.json"
EDIT_FIELDS = [
    ("author", "Tekijä"),
    ("title", "Otsikko"),
    ("year", "Vuosi"),
    ("tags", "Tagit"),
]


class ConsoleIO:
    def read(self, prompt=""):
        return input(prompt)

    def write(self, value):
        print(value)


class App:
    def __init__(self, io, file_path=DEFAULT_FILE):
        self.io = io
        self.file_path = file_path
        self.references = load_references(file_path)

    def run(self):
        while True:
            command = self.io.read(
                "Komento (lisaa, doi, listaa, hae, muokkaa, poista, export tai lopeta): "
            )

            if command == "lisaa":
                self.add_reference()
            elif command == "doi":
                self.add_from_doi()
            elif command == "listaa":
                self.list_references()
            elif command == "hae":
                self.search_by_tag()
            elif command == "muokkaa":
                self.edit_reference()
            elif command == "poista":
                self.remove_reference()
            elif command == "export":
                export_bibtex(self.references, "references.bib")
            elif command == "lopeta":
                break
            else:
                self.io.write("Tuntematon komento")

    def add_reference(self):
        reference = {
            "type": self.ask_field(
                "Viitteen tyyppi (book, article, inproceedings): ",
                validate_type,
            ),
            "author": self.ask_field("Tekijät: ", validate_authors, parse_authors),
            "title": self.ask_field("Otsikko: ", validate_title),
            "year": self.ask_field("Julkaisuvuosi: ", validate_year),
            "tags": self.ask_field(
                "Tagit (erota pilkulla): ",
                validate_tags,
                parse_tags,
            ),
        }

        self.store_reference(reference)

    def store_reference(self, reference):
        existing_keys = [ref.get("key", "") for ref in self.references]
        reference["key"] = generate_key(
            reference["author"], reference["year"], existing_keys
        )

        self.references.append(reference)
        save_references(self.references, self.file_path)
        self.io.write(f"Viite lisätty, viiteavain: {reference['key']}")

    def add_from_doi(self):
        text = self.io.read("DOI-tunniste (esim. 10.1145/2380552.2380613): ")
        doi = normalize_doi(text)

        if doi is None:
            self.io.write("DOI-tunniste on virheellinen. Muoto on 10.xxxx/tunniste")
            return

        self.io.write("Haetaan tietoja...")

        try:
            reference = parse_crossref(fetch_crossref(doi))
        except DoiError as error:
            self.io.write(str(error))
            self.io.write("Viitettä ei tallennettu")
            return

        reference["tags"] = []

        if not reference["author"] or not reference["title"] or not reference["year"]:
            self.io.write("Haetuista tiedoista puuttui tekijä, otsikko tai vuosi")
            self.io.write("Viitettä ei tallennettu")
            return

        self.io.write("")
        self.io.write("Haetut viitetiedot:")
        self.io.write(
            f"{format_authors(reference['author'])}. "
            f"{reference['title']}, {reference['year']}."
        )
        self.io.write("")

        confirmation = self.io.read(
            "Tallennetaanko viite? (kyllä/ei): "
        ).strip().casefold()

        if confirmation == "kyllä":
            self.store_reference(reference)
        else:
            self.io.write("Viitettä ei tallennettu.")

    def ask_field(self, prompt, validator, parser=None):
        """Kysyy kenttää, kunnes syöte läpäisee tarkistuksen."""
        while True:
            value = self.io.read(prompt)
            checked = parser(value) if parser else value
            errors = validator(checked)

            if not errors:
                return checked

            for error in errors:
                self.io.write(error)

    def list_references(self):

        if not self.references:
            self.io.write("Ei tallennettuja viitteitä.")
            return

        for reference in sorted(self.references, key=sort_key):
            self.io.write(format_reference(reference))

    def search_by_tag(self):
        tag = self.io.read("Tagi: ").strip().casefold()

        author = self.io.read("Tekijä: ").strip().casefold()
        title = self.io.read("Otsikko: ").strip().casefold()
        year = self.io.read("Vuosi: ").strip().casefold()

        if not any([tag, author, title, year]):
            self.io.write("Anna vähintään yksi hakuehto.")
            return

        results = []

        for reference in self.references:
            if tag and tag not in [
                item.casefold() for item in reference.get("tags", [])
            ]:
                continue

            if author and author not in author_text(reference).casefold():
                continue

            if title and title not in reference["title"].casefold():
                continue

            if year and year != str(reference["year"]).casefold():
                continue

            results.append(reference)

        if not results:
            self.io.write("Hakuehdoilla ei löytynyt viitteitä.")
            return

        self.io.write(f"Löytyi {len(results)} viitettä:")

        for reference in sorted(results, key=sort_key):
            self.io.write(format_reference(reference))

            
    def remove_reference(self):
        if not self.references:
            self.io.write("Ei poistettavia viitteitä.")
            return

        key = self.io.read("Anna poistettavan viitteen avain: ")

        reference = next((ref for ref in self.references if ref.get("key") == key), None)

        if reference is None:
            self.io.write("Viitettä ei löytynyt.")
            return

        self.io.write("Olet poistamassa seuraavaa viitettä:")
        self.io.write(format_reference(reference))

        confirmation = self.io.read("Haluatko varmasti poistaa viitteen? (kyllä/ei): ").lower()

        if confirmation == "kyllä":
            self.references.remove(reference)
            save_references(self.references, self.file_path)
            self.io.write("Viite poistettu.")
        else:
            self.io.write("Viitettä ei poistettu.")

    def find_reference(self, key):
        for reference in self.references:
            if reference.get("key", "").lower() == key.lower():
                return reference
        return None

    def ask_edits(self, reference):
        """Kysyy muokattavat kentät nykyiset arvot näyttäen."""
        changes = {}

        for field, label in EDIT_FIELDS:
            if field == "author":
                current = author_text(reference)
            elif field == "tags":
                current = ", ".join(reference.get("tags", []))
            else:
                current = reference[field]

            value = self.io.read(f"{label} [{current}]: ").strip()

            if value:
                changes[field] = value

        return changes

    def edit_reference(self):
        key = self.io.read("Muokattavan viitteen viiteavain: ").strip()
        reference = self.find_reference(key)

        if reference is None:
            self.io.write(f"Viitettä avaimella {key} ei löytynyt")
            return

        self.io.write(f"Muokataan viitettä {reference['key']}")
        self.io.write("")

        changes = self.ask_edits(reference)
        self.apply_edits(reference, changes)

    def apply_edits(self, reference, changes):
        """Validoi, päivittää ja tallentaa viitteen muokkaukset."""

        if not changes:
            self.io.write("Mitään muutoksia ei tehty.")
            return

        updated_reference = reference.copy()

        for field, value in changes.items():
            if field == "author":
                updated_reference[field] = parse_authors(value)
            elif field == "tags":
                if value.strip() == "-":
                    updated_reference[field] = []
                else:
                    updated_reference[field] = parse_tags(value)
            else:
                updated_reference[field] = value.strip()

        errors = validate_reference(updated_reference)

        if errors:
            for error in errors:
                self.io.write(error)

            self.io.write("Muutoksia ei tallennettu.")
            return

        reference.update(updated_reference)

        save_references(self.references, self.file_path)

        self.io.write("Viite päivitetty onnistuneesti.")


def author_text(reference):
    """Palauttaa tekijät yhtenä merkkijonona (lista tai merkkijono)."""
    authors = reference["author"]
    if isinstance(authors, list):
        return "; ".join(authors)
    return authors


def parse_authors(text):
    return [author.strip() for author in text.split(";") if author.strip()]


def parse_tags(text):
    """Muuttaa pilkulla erotellut tagit listaksi."""
    tags = [tag.strip() for tag in text.split(",") if tag.strip()]

    unique_tags = []
    for tag in tags:
        if tag.casefold() not in [t.casefold() for t in unique_tags]:
            unique_tags.append(tag)

    return unique_tags


def format_authors(authors):
    """Muuttaa ['Martin, Robert', 'Kela, Anssi'] muotoon 'Robert Martin and Anssi Kela'."""
    if isinstance(authors, str):  # vanhat tiedostot
        authors = [authors]

    names = []
    for author in authors:
        if "," in author:
            last, first = [part.strip() for part in author.split(",", 1)]
            names.append(f"{first} {last}")
        else:
            names.append(author.strip())

    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def sort_key(reference):
    """Järjestää tekijän ja sitten otsikon mukaan kirjainkoosta riippumatta."""
    return (author_text(reference).casefold(), reference["title"].casefold())


def format_reference(reference):
    key = reference.get("key", "-")
    tags = reference.get("tags", [])
    tag_text = f" | Tagit: {', '.join(tags)}" if tags else ""

    return (
        f"[{key}] "
        f"{format_authors(reference['author'])}. "
        f"{reference['title']}, "
        f"{reference['year']}."
        f"{tag_text}"
    )


def main():
    App(ConsoleIO()).run()


if __name__ == "__main__":
    main()
