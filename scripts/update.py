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


def extract_playlist_info(url):
    """
    Lädt die abgegriffene M3U8-Datei und liest
    ausschließlich VERSION und STREAM-INF aus.

    Die abgegriffene URL bleibt unverändert.
    """

    try:
        response = SESSION.get(
            url,
            timeout=30,
        )
        response.raise_for_status()

        lines = response.text.splitlines()

        if not lines or lines[0].strip() != "#EXTM3U":
            print("Ungültiger M3U8-Inhalt.")
            return None

        version = None
        stream_info = None

        for line in lines:

            line = line.strip()

            if line.startswith("#EXT-X-VERSION:"):
                version = line

            elif line.startswith("#EXT-X-STREAM-INF:"):
                stream_info = line
                break

        if not stream_info:
            print("Kein EXT-X-STREAM-INF gefunden.")
            return None

        if not version:
            print("Keine EXT-X-VERSION gefunden.")
            return None

        return version, stream_info

    except requests.RequestException as error:
        print(f"Fehler beim Laden der Playlist: {error}")
        return None


def save_stream(channel, name, url):
    """
    Speichert eine reduzierte M3U8-Master-Playlist.

    Übernommen werden:
    - EXT-X-VERSION aus der Originaldatei
    - EXT-X-STREAM-INF aus der Originaldatei
    - die ursprünglich abgegriffene M3U8-URL
    """

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    print(f"{name}: Lese Playlist-Informationen ...")

    playlist_info = extract_playlist_info(url)

    if not playlist_info:
        print(f"{name}: Playlist-Informationen konnten nicht gelesen werden.")
        return False

    version, stream_info = playlist_info

    content = (
        "#EXTM3U\n"
        f"{version}\n"
        "#EXT-X-STREAM-INF:\n"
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
