from flask import Flask , g 
from flask_cors import CORS

from auth.signup import register
from auth.login import logindb
import os 
from dotenv import load_dotenv
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

load_dotenv()
app = Flask(__name__)
app.config['MAIL_SERVER'] = os.getenv("MAILSERVER") 
app.config['MAIL_PORT'] = os.getenv("MAILPORT")
app.config['MAIL_USE_SSL'] =  True
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USERNAME'] = os.getenv("MAILUSERNAME")
app.config['MAIL_PASSWORD'] = os.getenv("MAILPASSWORD")

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DB_CONNECTION")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db_table = SQLAlchemy(app)
migrate = Migrate(app, db=db_table)

CORS(app=app , supports_credentials=True)


@app.route("/", methods=["GET"])
def index():
    return {"Hello":"WELCOME TO CHATME AI BACKEND FOR AUTH"}

@app.route("/signup" , methods=["POST"])
def signuproute():
    result = register()
    return result

@app.route("/login", methods=["POST"])
def loginroute():
    result = logindb()
    return result