
from config import DOCS, CHANNELS
from scraper import fetch_page, extract_metadata

DOCS.mkdir(exist_ok=True)


def get_authorized_stream(channel, settings):
    """
    Schnittstelle für einen späteren,
    autorisierten Stream-Provider.

    Ohne freigegebenen Provider wird nichts geändert.
    """

    return None


def save_stream(channel, name, stream_url):
    """
    Speichert eine einzelne Stream-Adresse.
    """

    if not stream_url:
        return False

    if not stream_url.startswith("https://"):
        return False

    output = DOCS / f"{channel}.m3u8"

    output.write_text(
        stream_url + "\n",
        encoding="utf-8",
    )

    print(f"{name}: Datei aktualisiert.")

    return True


def main():

    print("IPTV-Aktualisierung gestartet.")

    for channel, settings in CHANNELS.items():

        name = settings["name"]
        source = settings["source"]

        print(f"\nPrüfe {name} ...")

        try:
            html = fetch_page(source)
            metadata = extract_metadata(html)

            print(f"Webseite erreichbar: {name}")
            print(f"Seitentitel: {metadata['title']}")

            stream_url = get_authorized_stream(
                channel,
                settings,
            )

            if not stream_url:
                print(
                    f"{name}: Keine autorisierte "
                    "Stream-Adresse verfügbar."
                )
                continue

            save_stream(
                channel,
                name,
                stream_url,
            )

        except Exception as error:
            print(f"{name}: Fehler: {error}")

    print("\nVerarbeitung abgeschlossen.")


if __name__ == "__main__":
    main()
