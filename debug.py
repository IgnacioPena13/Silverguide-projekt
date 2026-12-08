import requests
from bs4 import BeautifulSoup

URL = "https://www.libertysilver.se/"
HEADERS = {"User-Agent": "Mynt-sidan school project"}

r = requests.get(URL, headers=HEADERS, timeout=10)
print("Statuskod:", r.status_code)          # ska vara 200
print("Antal tecken HTML:", len(r.text))
print("Finns 'Spotpris' i HTML?", "Spotpris" in r.text)

soup = BeautifulSoup(r.text, "html.parser")
for t in soup.find_all("table"):
    if "Spotpris" in t.get_text():
        print("\n--- Pristabellen ---")
        for row in t.find_all("tr"):
            print([c.get_text(" ", strip=True) for c in row.find_all(["td", "th"])])