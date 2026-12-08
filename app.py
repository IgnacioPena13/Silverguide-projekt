from flask import Flask, jsonify, render_template, request

from berakningslogik import berakna_myntvarde

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    resultat = None
    fel = None

    if request.method == "POST":
        try:
            resultat = berakna_myntvarde(
                valor=request.form.get("valor"),
                artal=request.form.get("artal"),
                vikt=request.form.get("vikt"),
            )
        except ValueError as exc:
            fel = str(exc)

    return render_template("index.html", resultat=resultat, fel=fel)


@app.route("/api/hej/<namn>")
def hej(namn):
    return jsonify({"hälsning": f"Hej {namn}"})