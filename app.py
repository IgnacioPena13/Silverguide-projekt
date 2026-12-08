import time
from flask import Flask, jsonify, render_template, request
from webscraping import get_silver_price_per_gram, get_coins

app = Flask(__name__)

# Silverhalt (finhet) per valör, 0.0–1.0
# OBS: platshållare! Byt ut mot riktiga värden från era källor.
FINENESS = {
    "Daler": 0.0,
    "Mark": 0.0,
    "Ferding": 0.0,
    "Öre": 0.0,
    "Örtug": 0.0,
    "Fyrk": 0.0,
    "Penning": 0.0,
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
        except Exception as e:
            print("Kunde inte hämta silverpris:", e)
    return _cache["silver_price"]


def cached_coins():
    if _cache["coins"] is None or time.time() - _cache["coins_fetched_at"] > CACHE_SECONDS:
        try:
            _cache["coins"] = get_coins("silvermynt")
            _cache["coins_fetched_at"] = time.time()
        except Exception as e:
            print("Kunde inte hämta mynt:", e)
            return []
    return _cache["coins"]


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
            fineness = FINENESS.get(valor, 0)
            silver_gram = vikt * fineness
            result = {
                "valor": valor,
                "artal": artal,
                "vikt": vikt,
                "fineness": fineness,
                "silver_gram": round(silver_gram, 2),
                "price_per_gram": silver_price,
                "value": round(silver_gram * silver_price, 2),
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