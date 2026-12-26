
import requests


def fetch_page(url):
    """
    Ruft eine Webseite ab und liefert ihren HTML-Inhalt.
    """

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; IPTVUpdater/1.0)"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=20,
    )

    response.raise_for_status()

    return response.text


def extract_metadata(html):
    """
    Allgemeine HTML-Auswertung.

    Kann später für autorisierte Quellen erweitert werden.
    """

    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""

    return {
        "title": title,
        "html_length": len(html),
    }
