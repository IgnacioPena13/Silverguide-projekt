from flask import Flask, jsonify, render_template
app = Flask(__name__)

@app.route("/")
def index():
    return render_template("exempelindex.html")

@app.route("/api/hej/<namn>")
def hej(namn):  
    return jsonify({"hälsning": f"Hej {namn}"})

