from flask import Flask, jsonify, render_template, request

from berakningslogik import berakna_myntvarde

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    fel = None

    if request.method == "POST":
        try:
            resultat = berakna_myntvarde(
                valor=request.form.get("valor"),
                artal=request.form.get("artal"),
                vikt=request.form.get("vikt"),
            )
        except ValueError as exc:
            # Vid fel: tillbaka till formuläret med felmeddelande
            return render_template("index.html", fel=str(exc))
        except Exception:
            return render_template(
                "index.html",
                fel="Kunde inte hämta silverpriset just nu. Försök igen senare.",
            )

        # Vid lyckad beräkning: visa det på formulärsidan
        return render_template("index.html", resultat=resultat)

    return render_template("index.html")


@app.route("/api/hej/<namn>")
def hej(namn):
    return jsonify({"hälsning": f"Hej {namn}"})
