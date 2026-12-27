
from pathlib import Path
from urllib.parse import urlparse, urljoin
import re
import requests

from config import CHANNELS, DOCS


HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; IPTVUpdater/1.0)"
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)


def find_stream(source):
    """
    Ruft eine Quellseite ab und sucht nach
    einer vollständigen M3U8-Adresse.
    """

    try:
        response = SESSION.get(
            source,
            timeout=30,
        )
        response.raise_for_status()

        html = response.text

        matches = re.findall(
            r'https://[^"\'\s<>]+?\.m3u8(?:\?[^"\'\s<>]*)?',
            html,
            re.IGNORECASE,
        )

        if not matches:
            return None

        return matches[0]

    except requests.RequestException as error:
        print(f"Fehler beim Abrufen: {error}")
        return None


def validate_stream(url):
    """Prüft das Format der Adresse."""

    if not url:
        return False

    parsed = urlparse(url)

    return (
        parsed.scheme == "https"
        and bool(parsed.netloc)
        and parsed.path.lower().endswith(".m3u8")
    )


def download_playlist(url):
    """
    Lädt den tatsächlichen M3U8-Inhalt herunter.
    Berücksichtigt automatische HTTP-Weiterleitungen.
    """

    try:
        response = SESSION.get(
            url,
            timeout=30,
        )

        response.raise_for_status()

        content = response.text.strip()

        if not content.startswith("#EXTM3U"):
            print("Ungültiger M3U8-Inhalt.")
            return None, None

        # Tatsächliche URL nach Weiterleitungen
        final_url = response.url

        return content, final_url

    except requests.RequestException as error:
        print(f"Fehler beim Laden der Playlist: {error}")
        return None, None


def complete_uris(content, base_url):
    """
    Ergänzt relative URIs innerhalb der M3U8-Datei.

    Unterstützt:
    - URI="index_1.m3u8"
    - index_0.m3u8
    - absolute URLs (bleiben unverändert)
    """

    base = base_url

    def replace_attribute(match):
        uri = match.group(1)

        if uri.startswith(("http://", "https://", "data:")):
            return match.group(0)

        absolute_uri = urljoin(base, uri)

        return f'URI="{absolute_uri}"'

    # URI-Attribute in EXT-X-Tags
    content = re.sub(
        r'URI="([^"]+)"',
        replace_attribute,
        content,
    )

    # Einzelne Playlist-Zeilen
    lines = []

    for line in content.splitlines():

        stripped = line.strip()

        if stripped and not stripped.startswith("#"):

            if not stripped.startswith(
                ("http://", "https://", "data:")
            ):
                stripped = urljoin(base, stripped)

            line = stripped

        lines.append(line)

    return "\n".join(lines) + "\n"


def save_stream(channel, name, url):
    """
    Lädt die Playlist herunter, vervollständigt
    relative URIs und speichert den Inhalt.
    """

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    print(f"{name}: Lade Playlist ...")

    content, final_url = download_playlist(url)

    if not content:
        print(f"{name}: Playlist konnte nicht geladen werden.")
        return False

    # Relative URLs vervollständigen
    content = complete_uris(content, final_url)

    DOCS.mkdir(exist_ok=True)

    output = DOCS / f"{channel}.m3u8"

    output.write_text(
        content,
        encoding="utf-8",
    )

    print(f"{name}: Playlist erfolgreich aktualisiert.")

    return True


def main():

    print("IPTV-Update gestartet.\n")

    DOCS.mkdir(exist_ok=True)

    for channel, settings in CHANNELS.items():

        name = settings["name"]
        source = settings["source"]

        print(f"Prüfe {name} ...")

        url = find_stream(source)

        if not url:
            print(f"{name}: Keine M3U8-Adresse gefunden.")
            continue

        print(f"{name}: M3U8-Adresse gefunden.")

        save_stream(channel, name, url)

    print("\nVerarbeitung abgeschlossen.")


if __name__ == "__main__":
    main()
