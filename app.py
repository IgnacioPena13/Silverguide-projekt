from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    # När form skickas körs detta if-sats
    if request.method == "POST":
        valor = request.form.get("valor")
        vikt = request.form.get("vikt")
        artal = request.form.get("artal")
        return render_template(
            "omrakning_mynt.html", valor=valor, vikt=vikt, artal=artal
        ), 200
    return render_template("index.html")


@app.route("/api/hej/<namn>")
def hej(namn):
    return jsonify({"hälsning": f"Hej {namn}"})


@app.errorhandler(404)
def finns_inte(e):
    return render_template("400.html", fel="Sidan hittades inte"), 404
