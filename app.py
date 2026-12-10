from flask import Flask, render_template, request

from validering import validera_alder, validera_valor, validera_vikt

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

