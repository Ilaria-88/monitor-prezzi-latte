"""
Scraping del prezzo latte spot nazionale (fonte CLAL).
La query Google indicata punta a https://www.clal.it/?section=latte_spot_italia;
se quella pagina non espone più i dati (redirect JS), si usano i dati equivalenti
su index.php?section=latte_verona (tabella ufficiale CCIAA Verona, €/100 l).
"""

from __future__ import annotations

import re
import sys
from urllib.parse import parse_qs, unquote, urlparse

import mysql.connector
import requests
from bs4 import BeautifulSoup
from win10toast import ToastNotifier

# Inserisci qui le credenziali del tuo database MySQL locale.
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "monitor_agricolo"

DB_CONFIG = {
    "host": DB_HOST,
    "user": DB_USER,
    "password": DB_PASSWORD,
    "database": DB_NAME,
}

GOOGLE_SEARCH_URL = (
    "https://www.google.com/search?q=https://www.clal.it/%3Fsection%3Dlatte_spot_italia"
)
CLAL_SPOT_SECTION = "https://www.clal.it/index.php?section=latte_spot_italia"
CLAL_VERONA_FALLBACK = "https://www.clal.it/index.php?section=latte_verona"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}

PRICE_CELL = re.compile(r"^\d+,\d{2}$")
SOGLIA_PREZZO = 34.05


def _decode_google_target_url(google_url: str) -> str:
    parsed = urlparse(google_url)
    if parsed.netloc.endswith("google.com") and parsed.path.startswith("/search"):
        q = parse_qs(parsed.query).get("q", [""])[0]
        return unquote(q).strip() or CLAL_SPOT_SECTION
    return google_url


def _italian_to_float(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def _page_has_spot_redirect(html: str) -> bool:
    return "redirectfrom=latte_spot_italia" in html or (
        "latte_spot_italia" in html and "window.location.href" in html
    )


def _fetch(url: str) -> str:
    r = requests.get(url, headers=HEADERS, timeout=45)
    r.raise_for_status()
    r.encoding = r.apparent_encoding or "utf-8"
    return r.text


def _latest_spot_min_max_eur_per_100l(html: str) -> tuple[float, float]:
    soup = BeautifulSoup(html, "html.parser")
    for table in soup.find_all("table"):
        text = table.get_text(" ", strip=True)
        if "crudo spot nazionale" not in text.lower():
            continue
        if "100lt" not in text.lower() and "/ 100lt" not in text.lower():
            continue
        for tr in table.find_all("tr"):
            cells = [td.get_text(strip=True) for td in tr.find_all("td")]
            if len(cells) < 4:
                continue
            min_s, max_s = cells[-3], cells[-2]
            if PRICE_CELL.match(min_s) and PRICE_CELL.match(max_s):
                return _italian_to_float(min_s), _italian_to_float(max_s)
    raise ValueError("Impossibile trovare la tabella prezzi spot nazionale (€/100 l).")


def _price_column_name(cursor: object) -> str:
    cursor.execute(
        """
        SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'prezzi_latte'
        ORDER BY ORDINAL_POSITION
        """,
        (DB_CONFIG["database"],),
    )
    rows = cursor.fetchall()
    if not rows:
        raise RuntimeError("Tabella prezzi_latte non trovata o senza colonne.")
    by_lower = {str(r[0]).lower(): str(r[0]) for r in rows}
    for key in ("prezzo", "prezzo_medio", "valore", "importo", "prezzo_euro"):
        if key in by_lower:
            return by_lower[key]
    raise RuntimeError(
        "In prezzi_latte serve una colonna prezzo riconosciuta "
        "(es. prezzo, prezzo_medio, valore, importo, prezzo_euro)."
    )


def _notify_prezzo(prezzo: float) -> None:
    toaster = ToastNotifier()
    titolo = (
        "⚠️ PREZZO SOTTO SOGLIA"
        if prezzo < SOGLIA_PREZZO
        else "Monitor prezzi latte"
    )
    messaggio = f"Prezzo estratto: {prezzo:.2f} €/100 l"
    toaster.show_toast(titolo, messaggio, duration=10, threaded=True)


def _save_prezzo_latte(prezzo: float) -> None:
    conn = mysql.connector.connect(**DB_CONFIG)
    try:
        cur = conn.cursor()
        col = _price_column_name(cur)
        cur.execute(
            f"INSERT INTO prezzi_latte (`{col}`) VALUES (%s)",
            (prezzo,),
        )
        conn.commit()
    finally:
        conn.close()


def main() -> None:
    start = GOOGLE_SEARCH_URL
    if len(sys.argv) > 1:
        start = sys.argv[1]

    clal_url = _decode_google_target_url(start)
    html = _fetch(clal_url)

    if _page_has_spot_redirect(html):
        html = _fetch(CLAL_VERONA_FALLBACK)

    min_eur, max_eur = _latest_spot_min_max_eur_per_100l(html)
    mid = round((min_eur + max_eur) / 2, 2)

    print(mid)
    _save_prezzo_latte(mid)
    _notify_prezzo(mid)
    print("Dato salvato con successo!")


if __name__ == "__main__":
    main()
