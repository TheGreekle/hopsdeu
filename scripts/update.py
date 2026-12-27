from pathlib import Path
from urllib.parse import urlparse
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


def save_stream(channel, name, url):
    """
    Speichert die abgegriffene M3U8-URL direkt.

    Die erzeugte Playlist enthält ausschließlich:
    - #EXTM3U
    - #EXT-X-VERSION
    - #EXT-X-STREAM-INF
    - die abgegriffene M3U8-Adresse
    """

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    print(f"{name}: Speichere M3U8-Adresse ...")

    # Minimale M3U8-Master-Playlist
    content = (
        "#EXTM3U\n"
        "#EXT-X-VERSION:3\n"
        "#EXT-X-STREAM-INF:BANDWIDTH=8000000\n"
        f"{url}\n"
    )

    DOCS.mkdir(exist_ok=True)

    output = DOCS / f"{channel}.m3u8"

    output.write_text(
        content,
        encoding="utf-8",
    )

    print(f"{name}: M3U8 erfolgreich aktualisiert.")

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
