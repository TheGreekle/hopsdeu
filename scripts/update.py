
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

        # Ersten Treffer verwenden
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


def check_stream(url):
    """Prüft die Erreichbarkeit."""

    try:
        response = SESSION.get(
            url,
            timeout=20,
            stream=True,
        )

        try:
            return response.status_code == 200
        finally:
            response.close()

    except requests.RequestException:
        return False


def save_stream(channel, name, url):
    """Speichert die gefundene Adresse."""

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    if not check_stream(url):
        print(f"{name}: Stream nicht erreichbar.")
        return False

    DOCS.mkdir(exist_ok=True)

    output = DOCS / f"{channel}.m3u8"

    playlist = (
        "#EXTM3U\n"
        f"#EXTINF:-1,{name}\n"
        f"{url}\n"
    )
    
    output.write_text(
        playlist,
        encoding="utf-8",
    )

    print(f"{name}: Datei aktualisiert.")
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
