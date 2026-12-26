
from pathlib import Path

DOCS = Path("docs")

CHANNELS = {
    "superrtl": "SuperRTL",
    "rtlup": "RTLup",
    "voxup": "VOXup",
    "dmax": "DMAX",
    "prosiebenmaxx": "Pro7Maxx",
    "tele5": "TELE5",
    "disney": "DisneyTV",
    "kabeleinsdoku": "KabelEinsDoku",
    "tlc": "TLC",
}

# Hier kommen später ausdrücklich freigegebene
# Stream-Adressen hinein.
STREAMS = {
    # "superrtl": "https://example.com/stream.m3u8",
}

DOCS.mkdir(exist_ok=True)

for channel, name in CHANNELS.items():
    stream_url = STREAMS.get(channel)

    if not stream_url:
        print(f"{name}: Noch keine Stream-Adresse hinterlegt.")
        continue

    content = (
        "#EXTM3U\n"
        f"#EXTINF:-1,{name}\n"
        f"{stream_url}\n"
    )

    output = DOCS / f"{channel}.m3u"
    output.write_text(content, encoding="utf-8")
    print(f"{name}: M3U-Datei erstellt.")

print("Verarbeitung abgeschlossen.")
