from flask import Flask, jsonify, render_template, request, url_for
app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        valor = request.form.get("valor")
        vikt = request.form.get("vikt")
        artal = request.form.get("artal")
    
    return render_template("index.html")

@app.route("/api/hej/<namn>")
def hej(namn):  
    return jsonify({"hälsning": f"Hej {namn}"})

