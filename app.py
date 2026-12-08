import time

import requests
from flask import Flask, render_template, request

from penningar import PENNINGAR_PER_VALÖR, till_penningar
from webscraping import get_coins, get_silver_price_per_gram

app = Flask(__name__)


# (från_år, till_år, silverhalt) — källa: Numista / Standard Catalog of World Coins
SILVERHALT = {
    "Daler": [
        (1650, 1776, 0.875),
    ],
    "Mark": [
        (1663, 1718, 0.694),
    ],
    "Ferding": [1561, 1581, 0.4375],  
    "Öre": [
        (1623, 1627, 0.250),
        (1633, 1653, 0.375),
    ],
    "Örtug": [
        (1370, 1450, 0.81),   # osäker källa
        (1524, 1527, 0.469),
        (1589, 1590, 0.205),
    ],
    "Fyrk": [
        (1529, 1532, 0.266),
        (1576, 1577, 0.105),
        (1624, 1776, 0.0),    # kopparmynt
    ],
    "Penning": [
        (1545, 1548, 0.125),
    ],
}



CACHE_SECONDS = 60 * 60  # 1 timme
_cache = {
    "silver_price": None, "price_fetched_at": 0,
    "coins": None, "coins_fetched_at": 0,
}


def cached_silver_price():
    if _cache["silver_price"] is None or time.time() - _cache["price_fetched_at"] > CACHE_SECONDS:
        try:
            _cache["silver_price"] = get_silver_price_per_gram()
            _cache["price_fetched_at"] = time.time()
        except (requests.RequestException, ValueError) as e:
            print("Kunde inte hämta silverpris:", e)
    return _cache["silver_price"]


def cached_coins():
    if _cache["coins"] is None or time.time() - _cache["coins_fetched_at"] > CACHE_SECONDS:
        try:
            _cache["coins"] = get_coins("silvermynt")
            _cache["coins_fetched_at"] = time.time()
        except (requests.RequestException, ValueError) as e:
            print("Kunde inte hämta mynt:", e)
            return []
    return _cache["coins"]

def motsvarigheter(valor, antal=1):
    penningar = till_penningar(**{valor.lower(): antal})
    resultat = {}
    for namn, värde in PENNINGAR_PER_VALÖR.items():
        antal_i_valor = penningar / värde
        resultat[namn] = int(antal_i_valor) if antal_i_valor.is_integer() else round(antal_i_valor, 2)
    return resultat



def get_silverhalt(valor, artal):
    try:
        artal = int(artal)
    except (TypeError, ValueError):
        return None
    for start, slut, halt in SILVERHALT.get(valor, []):
        if start <= artal <= slut:
            return halt
    return None


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    silver_price = cached_silver_price()
    coins = cached_coins()

    if request.method == "POST":
        valor = request.form.get("valor")
        artal = request.form.get("artal")
        try:
            vikt = float(request.form.get("vikt", ""))
        except ValueError:
            vikt = None

        if vikt is None or vikt <= 0:
            error = "Ange en giltig vikt."
        elif silver_price is None:
            error = "Kunde inte hämta silverpriset just nu."
        else:
            silverhalt = get_silverhalt(valor, artal)
            if silverhalt is None:
                silverhalt = 0
                error = f"Silverhalt för {valor} år {artal} saknas i vår data."
            silver_gram = vikt * silverhalt
            result = {
                "valor": valor,
                "artal": artal,
                "vikt": vikt,
                "silverhalt": silverhalt,
                "silver_gram": round(silver_gram, 2),
                "price_per_gram": silver_price,
                "value": round(silver_gram * silver_price, 2),
                "motsvarar": motsvarigheter(valor),
            }

    return render_template(
        "exempelindex.html",
        result=result,
        error=error,
        silver_price=silver_price,
        coins=coins,
    )


if __name__ == "__main__":
    app.run(debug=True)