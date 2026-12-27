
from pathlib import Path
from urllib.parse import urlparse
import requests

from config import CHANNELS, DOCS


HEADERS = {
    "User-Agent": "IPTVUpdater/1.0"
}


def validate_stream(url):
    """Prüft eine vollständige HTTPS-M3U8-Adresse."""

    if not url:
        return False

    parsed = urlparse(url)

    return (
        parsed.scheme == "https"
        and bool(parsed.netloc)
        and parsed.path.lower().endswith(".m3u8")
    )


def check_stream(url):
    """Prüft, ob die Adresse erreichbar ist."""

    try:
        response = requests.get(
            url,
            headers=HEADERS,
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
    """Speichert eine gültige Stream-Adresse."""

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    if not check_stream(url):
        print(f"{name}: Adresse nicht erreichbar.")
        return False

    DOCS.mkdir(exist_ok=True)

    output = DOCS / f"{channel}.m3u8"
    output.write_text(url + "\n", encoding="utf-8")

    print(f"{name}: Datei aktualisiert.")
    return True


def main():

    print("IPTV-Update gestartet.\n")

    DOCS.mkdir(exist_ok=True)

    for channel, settings in CHANNELS.items():

        name = settings["name"]

        print(f"Prüfe {name} ...")

        # Hier wird die autorisierte Quelle
        # über eine dafür vorgesehene Schnittstelle
        # abgefragt.

        print(f"{name}: Noch keine Quelle angebunden.")

    print("\nVerarbeitung abgeschlossen.")


if __name__ == "__main__":
    main()
