"""
Den här filen hämtar silverpriser och information om silvermynt från
Liberty Silvers webbplats. Detta görs med något som kallas web scraping,
vilket innebär att programmet automatiskt besöker en webbplats och läser
av information från den, ungefär som en person skulle göra manuellt.
På så sätt kan programmet hämta aktuella priser utan att användaren
behöver skriva in dem själv.
"""
import re

import requests
from bs4 import BeautifulSoup

BASE = "https://www.libertysilver.se"
HEADERS = {"User-Agent": "Mynt-sidan school project (contact: your-email)"}


def parse_sek(text):
    """Rensar bort onödiga tecken från ett pris och omvandlar det till ett tal."""
    cleaned = re.sub(r"[^\d,]", "", text)
    return float(cleaned.replace(",", ".")) if cleaned else None


def parse_weight_grams(text):
    """Hämtar myntets vikt från texten och omvandlar den till gram."""
    m = re.search(r"\(([\d\s,]+)\s*gram\)", text)
    if m:
        return parse_sek(m.group(1))
    m = re.search(r"Finvikt:\s*([\d\s,]+)\s*kg", text)
    if m:
        return parse_sek(m.group(1)) * 1000
    return None


def get_spot_prices():
    """Hämtar aktuella priser på ädelmetaller från Liberty Silvers webbplats."""
    html = requests.get(BASE + "/", headers=HEADERS, timeout=10).text
    soup = BeautifulSoup(html, "html.parser")
    table = next(
        (t for t in soup.find_all("table") if "Spotpris" in t.get_text()), None
    )
    if table is None:
        return []
    prices = []
    for row in table.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in row.find_all("td")]
        if len(cells) >= 2:
            prices.append(
                {
                    "metal": cells[0],
                    "price_sek": parse_sek(cells[1]),
                    "change": cells[3] if len(cells) > 3 else None,
                }
            )
    return prices


def get_silver_price_per_gram():
    """Hämtar silverpriset och returnerar det lägsta tillgängliga priset per gram."""
    silver_prices = [
        p["price_sek"]
        for p in get_spot_prices()
        if p["metal"].lower() == "silver" and p["price_sek"]
    ]
    return min(silver_prices) if silver_prices else None


def get_coins(category="silvermynt"):
    """Hämtar information om silvermynt, exempelvis namn, vikt och priser."""
    html = requests.get(f"{BASE}/kopa/{category}", headers=HEADERS, timeout=10).text
    soup = BeautifulSoup(html, "html.parser")
    coins = []
    for h2 in soup.find_all("h2"):
        link = h2.find("a", href=re.compile(r"/kopa/produkt/"))
        if not link:
            continue
        block = h2.find_parent(lambda tag: "Pris/gram" in tag.get_text())
        if block is None:
            continue
        text = block.get_text(" ", strip=True)
        price_per_gram = re.search(r"Pris/gram:\s*([\d\s,]+)\s*kr", text)
        buyback = re.search(r"Sälja till Liberty Silver:\s*([\d\s,]+)\s*kr", text)
        price_each = None
        for td in block.find_all("td"):
            if "kr" in td.get_text():
                price_each = parse_sek(td.get_text())
                break
        coins.append(
            {
                "name": link.get_text(strip=True),
                "url": BASE + link["href"],
                "weight_g": parse_weight_grams(text),
                "price_per_gram": parse_sek(price_per_gram.group(1))
                if price_per_gram
                else None,
                "price_each": price_each,
                "buyback": parse_sek(buyback.group(1)) if buyback else None,
            }
        )
    return coins


if __name__ == "__main__":
    print("Silverpris per gram:", get_silver_price_per_gram())
    for p in get_spot_prices():
        print(p)
    for coin in get_coins():
        print(coin)
