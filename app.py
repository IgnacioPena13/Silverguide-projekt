from flask import Flask, jsonify, render_template, request, url_for
from validering import validera_alder, validera_vikt, validera_valor

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    fel = None

    if request.method == "POST":
        try:
            valor = validera_valor(request.form.get("valor"))
            vikt = validera_vikt(request.form.get("vikt"))
            artal = validera_alder(request.form.get("artal"))
        except ValueError as exc:
            fel = str(exc)

    return render_template("index.html", fel=fel)

