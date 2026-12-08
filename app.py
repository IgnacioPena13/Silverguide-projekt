
from flask import Flask, render_template, request

from cache import cached_coins, cached_silver_price
from penningar import PENNINGAR_PER_VALÖR, till_penningar

app = Flask(__name__)


# (från_år, till_år, silverhalt) — källa: Numista / Standard Catalog of World Coins
SILVERHALT = {
    "Daler": [
        (1650, 1776, 0.875),
    ],
    "Mark": [
        (1663, 1718, 0.694),
    ],
    "Ferding": [
        (1561, 1581, 0.4375)
        ],  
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