import requests
from flask import Flask, jsonify, render_template, request, url_for

from berakning import berakna_total_varde
from cache import cached_silver_price

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    # När form skickas körs detta if-sats
    if request.method == "POST":
        try:
            payload ={
                "valor": request.form.get("valor"),
                "vikt": request.form.get("vikt"),
                "artal": request.form.get("artal"),
                "antal": request.form.get("antal"),
                }
            response = requests.post(
                url_for("api", _external=True), json=payload, timeout=5
            )
            response.raise_for_status()
            result = response.json()["total"]
            return render_template(
                "omrakning_mynt.html", result=result, silverpris=cached_silver_price()
                )
        except ValueError as exc:
            # Vid fel: tillbaka till formuläret med felmeddelande
            return render_template(
                "index.html", fel=str(exc), silverpris=cached_silver_price()
                )
        except requests.RequestException:
            return render_template(
                "index.html",
                fel="Kunde inte hämta silverpriset just nu. Försök igen senare.",
            )
    return render_template("index.html", silverpris=cached_silver_price())


@app.route("/api/mynt", methods=["POST"])
def api():
    data = request.get_json()
    try:
        antal = int(data["antal"])
        vikt = float(data["vikt"])
        artal = int(data["artal"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Ogiltig värden"}), 400

    kurs = cached_silver_price()
    if kurs is None:
        return jsonify({"fel": "Kunde inte hämta silverpriset just nu"}), 503

    beraknad_pris = berakna_total_varde(
        antal=antal,
        kurs=kurs,
        vikt=vikt,
        alder=artal,
    )
    return jsonify({"total": beraknad_pris})


@app.errorhandler(404)
def finns_inte(e):
    return render_template("400.html", fel="Sidan hittades inte"), 404
