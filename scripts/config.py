
from pathlib import Path

DOCS = Path("docs")

GITHUB_USER = "TheGreekle"
GITHUB_REPO = "hopsdeu"
GITHUB_BRANCH = "main"

CHANNELS = {
    "superrtl": {
        "name": "SuperRTL",
        "source": "https://www.2ix2.com/super-rtl-live/",
    },
    "rtlup": {
        "name": "RTLup",
        "source": "https://www.2ix2.com/rtlup/",
    },
    "voxup": {
        "name": "VOXup",
        "source": "https://www.2ix2.com/voxup/",
    },
    "dmax": {
        "name": "DMAX",
        "source": "https://www.2ix2.com/dmax/",
    },
    "prosiebenmaxx": {
        "name": "Pro7Maxx",
        "source": "https://www.2ix2.com/prosieben-maxx-tv/",
    },
    "tele5": {
        "name": "TELE5",
        "source": "https://www.2ix2.com/tele-5/",
    },
    "disney": {
        "name": "DisneyTV",
        "source": "https://www.2ix2.com/disney-channel/",
    },
    "kabeleinsdoku": {
        "name": "KabelEinsDoku",
        "source": "https://www.2ix2.com/kabel-1-doku/",
    },
    "kabeleinsbaby": {
        "name": "KabelEins",
        "source": "https://www.2ix2.com/kabel-1/",
    },
    "rtlzweifuny": {
        "name": "RTLzwei",
        "source": "https://www.2ix2.com/rtl2-live/",
    },
    "tlc": {
        "name": "TLC",
        "source": "https://www.2ix2.com/tlc/",
    },
    "servus": {
        "name": "ServusTV",
        "source": "https://www.2ix2.com/servus-tv/",
    },
}


def get_raw_url(channel):
    return (
        f"https://raw.githubusercontent.com/"
        f"{GITHUB_USER}/{GITHUB_REPO}/"
        f"{GITHUB_BRANCH}/docs/{channel}.m3u8"
    )
