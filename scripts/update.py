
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
    Sucht ausschließlich nach EXT-X-VERSION.

    Fehlt VERSION, wird None zurückgegeben.
    Das Fehlen führt nicht zum Abbruch.
    """

    try:
        response = SESSION.get(
            url,
            timeout=30,
        )
        response.raise_for_status()

        for line in response.text.splitlines():

            line = line.strip()

            if line.startswith("#EXT-X-VERSION:"):
                return line

        print("Keine EXT-X-VERSION gefunden. Fahre ohne VERSION fort.")
        return None

    except requests.RequestException as error:
        print(f"Playlist konnte nicht geladen werden: {error}")
        return None


def save_stream(channel, name, url):
    """
    Speichert eine reduzierte M3U8-Playlist.

    EXT-X-VERSION wird übernommen, wenn vorhanden.
    EXT-X-STREAM-INF wird immer textlich eingefügt.
    Die ursprüngliche M3U8-URL bleibt unverändert.
    """

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    print(f"{name}: Lese Playlist-Informationen ...")

    version = extract_playlist_info(url)

    content = (
        "#EXTM3U\n"
        f"{version + chr(10) if version else '#EXT-X-VERSION:'}"
        "#EXT-X-STREAM-INF:BANDWIDTH=1234567,RESOLUTION=1280x720\n"
        f"{url}"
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
