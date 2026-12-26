
from pathlib import Path
from urllib.parse import urlparse
import requests

from config import CHANNELS, DOCS


# Hier später autorisierte Stream-Adressen hinterlegen.
STREAMS = {
    # "kabeleinsdoku": "https://example.com/stream.m3u8",
}


def validate_stream(url):
    """Prüft das Format einer Stream-Adresse."""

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
            headers={"User-Agent": "IPTVUpdater/1.0"},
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
    """Speichert ausschließlich die reine Stream-Adresse."""

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    if not check_stream(url):
        print(f"{name}: Stream nicht erreichbar.")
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
        url = STREAMS.get(channel)

        print(f"Prüfe {name} ...")

        if not url:
            print(f"{name}: Keine Adresse konfiguriert.")
            continue

        save_stream(channel, name, url)

    print("\nVerarbeitung abgeschlossen.")


if __name__ == "__main__":
    main()
