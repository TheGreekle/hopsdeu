Skripte für die automatische M3U-Verarbeitung.

__________

Für weitere CHANNELS einfach in config.py erweitern: 

CHANNELS = {

    "senderdef": {
    
        "name": "sendername",
        
        "source": "https://…",
        
    },
    
}

__________

Dies in config.py dient nur zur manuellen Playlist-Erstellen und hat hier keine Funktion: 

def get_raw_url(channel):

    return (
        f"https://raw.githubusercontent.com/"
        
        f"{GITHUB_USER}/{GITHUB_REPO}/"
        
        f"{GITHUB_BRANCH}/docs/{channel}.m3u8"
        
    )


__________
——————————

scraper.py

import requests
from bs4 import BeautifulSoup


def fetch_page(url):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    return response.text


def extract_metadata(html):

    soup = BeautifulSoup(html, "html.parser")

    title = ""

    if soup.title:
        title = soup.title.get_text(strip=True)

    return {
        "title": title,
        "html_length": len(html),
    }
    
__________
—————————-
