Skripte für die automatische M3U-Verarbeitung.

__________

Für weitere CHANNELS einfach erweitern: 

CHANNELS = {

    "senderdef": {
    
        "name": "sendername",
        
        "source": "https://…",
        
    },
    
}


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
