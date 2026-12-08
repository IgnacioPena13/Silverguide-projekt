import requests
from flask import Flask, jsonify, render_template, request, url_for
from berakningslogik import berakna_myntvarde
from berakning import berakna_total_varde
from webscraping import get_silver_price_per_gram

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    # När form skickas körs detta if-sats
    if request.method == "POST":
        try:
            valor = request.form.get("valor")
            antal = 1
            vikt = request.form.get("vikt")
            artal = request.form.get("artal")
            payload = {"valor": valor, "vikt": vikt, "artal": artal, "antal": antal}
            response = requests.post(
                url_for("api", _external=True), json=payload, timeout=5
            )
            response.raise_for_status()
            result = response.json()["total"]
            return render_template("omrakning_mynt.html", result=result)
        except ValueError as exc:
        # Vid fel: tillbaka till formuläret med felmeddelande
            return render_template("index.html", fel=str(exc))
        except Exception:
            return render_template(
                "index.html",
                fel="Kunde inte hämta silverpriset just nu. Försök igen senare.",
            )
    return render_template("index.html")


@app.route("/api/mynt", methods=["POST"])
def api():
    data = request.get_json()

    antal = int(data["antal"])
    vikt = float(data["vikt"])
    artal = int(data["artal"])

    kurs = get_silver_price_per_gram()
    alder = artal

    beraknad_pris = berakna_total_varde(
        antal=antal,
        kurs=kurs,
        vikt=vikt,
        alder=alder,
    )
    return jsonify({"total": beraknad_pris})


@app.route("/api/hej/<namn>")
def hej(namn):
    return jsonify({"hälsning": f"Hej {namn}"})


@app.errorhandler(404)
def finns_inte(e):
    return render_template("400.html", fel="Sidan hittades inte"), 404
