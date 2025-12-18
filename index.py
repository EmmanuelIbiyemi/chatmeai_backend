from flask import Flask , g

from auth.signup import register
from auth.login import logindb

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return {"Helo":"Helo"}

@app.route("/signup" , methods=["POST"])
def signuproute():
    result = register()
    return result

@app.route("/login", methods=["POST"])
def loginroute():
    result = logindb()
    return result