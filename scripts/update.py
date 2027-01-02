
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
    Bei TS-Playlists:
        Bisheriges Verhalten beibehalten.
        (Siehe vorherige "def save_stream" 
         weiter unten als Kommentarblock.) 

    Bei verschachtelten M3U8-Playlists:
        Vollständigen Inhalt übernehmen und eigenständige
        M3U8-Zeilen durch die abgegriffene URL ersetzen.
    """

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    print(f"{name}: Lese Playlist ...")

    try:
        response = SESSION.get(
            url,
            timeout=30,
        )
        response.raise_for_status()

        lines = response.text.splitlines()

        # Prüfen, ob die Playlist verschachtelte M3U8 enthält.
        has_nested_m3u8 = any(
            urlparse(line.strip()).path.lower().endswith(".m3u8")
            for line in lines
            if line.strip() and not line.strip().startswith("#")
        )
        
        """
        has_nested_m3u8 = any(
            ".m3u8" in line.lower()
            and not line.strip().startswith("#")
            for line in lines
        )
        """

        if has_nested_m3u8:

            print(f"{name}: Verschachtelte M3U8 erkannt.")

            updated_lines = []
            
            for line in lines:
                
                stripped = line.strip()
                
                if (
                    stripped
                    and not stripped.startswith("#")
                    and urlparse(stripped).path.lower().endswith(".m3u8")
                ):
                    updated_lines.append(url)

                elif (
                    stripped.startswith("#EXT-X-STREAM-INF")
                ):
                    updated_lines.append("#EXT-X-STREAM-INF:BANDWIDTH=1999000,AVERAGE-BANDWIDTH=1234567,RESOLUTION=960x576")
                
                else:
                    updated_lines.append(line)

                """
                if (
                    ".m3u8" in stripped.lower()
                    and not stripped.startswith("#")
                ):
                    updated_lines.append(url)
                
                else:
                    updated_lines.append(line)
                """
                
            content = "\n".join(updated_lines)

        else:

            print(f"{name}: TS-Playlist erkannt. Verwende bisheriges Format.")

            version = None

            for line in lines:

                line = line.strip()

                if line.startswith("#EXT-X-VERSION:"):
                    version = line
                    break

            content = (
                "#EXTM3U\n"
                f"{version + chr(10) if version else ''}"
                "#EXT-X-STREAM-INF:BANDWIDTH=1999000,AVERAGE-BANDWIDTH=1234567,RESOLUTION=960x576\n"
                f"{url}"
            )

        DOCS.mkdir(exist_ok=True)

        output = DOCS / f"{channel}.m3u8"

        output.write_text(
            content + "\n",
            encoding="utf-8",
        )

        print(f"{name}: M3U8 erfolgreich aktualisiert.")

        return True

    except requests.RequestException as error:
        print(f"{name}: Playlist konnte nicht geladen werden: {error}")
        return False


"""
def save_stream(channel, name, url):
    ""
    Speichert eine reduzierte M3U8-Playlist.

    EXT-X-VERSION wird übernommen, wenn vorhanden.
    EXT-X-STREAM-INF wird immer textlich eingefügt.
    Die ursprüngliche M3U8-URL bleibt unverändert.
    ""

    if not validate_stream(url):
        print(f"{name}: Ungültige Adresse.")
        return False

    print(f"{name}: Lese Playlist-Informationen ...")

    version = extract_playlist_info(url)

    content = (
        "#EXTM3U\n"
        f"{version + chr(10) if version else ''}"
        "#EXT-X-STREAM-INF:BANDWIDTH=1234567,RESOLUTION=1200x720\n"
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
"""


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
