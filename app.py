import requests
from flask import Flask, jsonify, render_template, request

from berakningslogik import berakna_myntvarde

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            resultat = berakna_myntvarde(
                valor=request.form.get("valor"),
                artal=request.form.get("artal"),
                vikt=request.form.get("vikt"),
                antal=request.form.get("antal"),
            )
        except ValueError as exc:
            return render_template("index.html", fel=str(exc))
        except requests.RequestException:
            return render_template(
                "index.html",
                fel="Kunde inte hämta silverpriset just nu. Försök igen senare.",
            )
        return render_template("index.html", resultat=resultat)

    return render_template("index.html")


@app.route("/api/mynt", methods=["GET", "POST"])
def api():
    data = (
        request.args
        if request.method == "GET"
        else (request.get_json(silent=True) or {})
    )
    valor = data.get("valor") or data.get("valuta") or "Daler"
    artal = data.get("artal") or data.get("alder")
    vikt = data.get("vikt")
    antal = data.get("antal", 1)

    try:
        resultat = berakna_myntvarde(
            valor=valor,
            artal=artal,
            vikt=vikt,
            antal=antal,
        )
    except ValueError as exc:
        return jsonify({"fel": str(exc)}), 400
    except requests.RequestException:
        return jsonify({"fel": "Kunde inte hämta silverpriset just nu."}), 503

    return jsonify(
        {
            "total": resultat["totalt_varde"],
            "total_varde": resultat["totalt_varde"],
            "silverpris": resultat["silverpris_sek_per_gram"],
            **resultat,
        }
    )


@app.route("/api/hej/<namn>")
def hej(namn):
    return jsonify({"hälsning": f"Hej {namn}"})


@app.errorhandler(404)
def finns_inte(e):
    return render_template("400.html", fel="Sidan hittades inte"), 404
