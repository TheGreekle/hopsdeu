
from config import CHANNELS, DOCS, get_raw_url
from scraper import fetch_page, extract_metadata


def main():

    DOCS.mkdir(exist_ok=True)

    print("IPTV Update gestartet\n")

    for channel, settings in CHANNELS.items():

        name = settings["name"]
        source = settings["source"]

        print(f"Prüfe: {name}")

        try:
            html = fetch_page(source)
            metadata = extract_metadata(html)

            print(f"Webseite erreichbar: {metadata['title']}")

        except Exception as error:
            print(f"Fehler beim Abruf: {error}")

        print(f"Raw-Adresse: {get_raw_url(channel)}")
        print("-" * 50)

    print("\nVerarbeitung abgeschlossen.")


if __name__ == "__main__":
    main()
