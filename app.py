"""
Den här filen hanterar webbplatsens olika sidor och tar emot information
från användaren. Den skickar uppgifterna vidare för att beräkna myntens
värde och visar sedan resultat eller felmeddelanden. Här finns även en
API-funktion som gör det möjligt att hämta myntvärden utan att använda formuläret.
"""
import requests
from flask import Flask, jsonify, render_template, request

from berakningslogik import berakna_myntgrupper, berakna_myntvarde

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    """Tar emot användarens myntuppgifter, beräknar deras värde och visar resultatet på sidan."""
    if request.method == "POST":
        # getlist hämtar alla fält med samma namn - ett per myntgrupp
        grupper = [
            {"valor": v, "artal": a, "antal": n}
            for v, a, n in zip(
                request.form.getlist("valor"),
                request.form.getlist("artal"),
                request.form.getlist("antal"),
            )
        ]
        try:
            resultat = berakna_myntgrupper(grupper)
        except ValueError as exc:
            return render_template("index.html", fel=str(exc), grupper=grupper)
        except requests.RequestException:
            return render_template(
                "index.html",
                fel="Kunde inte hämta silverpriset just nu. Försök igen senare.",
                grupper=grupper,
            )
        return render_template("index.html", resultat=resultat)

    return render_template("index.html")


@app.route("/api/mynt", methods=["GET", "POST"])
def api():
    """Tar emot myntuppgifter via API och returnerar det beräknade värdet i JSON-format."""
    data = (
        request.args
        if request.method == "GET"
        else (request.get_json(silent=True) or {})
    )
    valor = data.get("valor") or data.get("valuta") or "Daler"
    artal = data.get("artal") or data.get("alder")
    antal = data.get("antal", 1)

    try:
        resultat = berakna_myntvarde(
            valor=valor,
            artal=artal,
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


@app.errorhandler(404)
def finns_inte(e):
    """Visar ett felmeddelande när användaren försöker öppna en sida som inte finns."""
    return render_template("400.html", fel="Sidan hittades inte"), 404
