from flask import Flask , request , jsonify, g
from flask_bcrypt import Bcrypt
import os
from dotenv import load_dotenv
#--for the connection of the db
import psycopg2


import datetime as date


# --- This is for the password encryption
from flask_bcrypt import Bcrypt


# from connection import 

#-- This is for the getting the connection

from connection.connect_db import get_Connection

import uuid
conn = get_Connection()

load_dotenv()

app = Flask(__name__)
bcrypt = Bcrypt(app=app)

# UPLOAD_FOLDER = os.path.join(app.root_path, "static", "media")
# UPLOAD_FOLDER_PROFILE = os.getenv("UPLOAD_DEST_PROFILE")
# UPLOAD_FOLDER_COVER = os.getenv("UPLOAD_DEST_COVER")
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# app.config['UPLOAD_FOLDER_PROFILE'] = UPLOAD_FOLDER_PROFILE
# app.config['UPLOAD_FOLDER_COVER'] = UPLOAD_FOLDER_COVER
app.secret_key = uuid.uuid4().hex

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

#---------These are the global varibles for the so i can update them incase
class Confirmers:
    def __init__(self):
        self.username: str = ""
        self.mail: str = ""
        self.password_confirm: str = ""

# confirmers = Confirmers()
RANDOM_SIZE: int=20


# @app.before_request
# def init_request_globals():
#     """
#     Ensure request-scoped globals exist on g so handlers can read/write
#     without relying on module-level variables.
#     """
#     g.username = ""
#     g.mail = ""
#     g.password_confirm = ""

#--- This is the regex function for looping and check if the email ends with @gmail.com
def emailchecker(email: str):
    check : bool = False
    if len(email) > 13:
        print("Email is more than 13 characters", email)
        if "@" in email and ".com" and "mail" in email:
            # Confirmers.mail = email
            return True
        elif len(email) < 13:
            return False
        
        try:
            print(Confirmers.mail)
        except Exception as e:
            print(f"{e} this is the reason")
            return ""
    else:
        print("This is email is less than < 13 characters")
        return ("Email can't be added")
    
def usernamechecker(username_check: str):
    try:
        if len(username_check) > 4:
            # return {"user sucessfull" :  200}
            return True
        else:
            return ("This is not a valid username!")
    except:
        return jsonify({"username error: ", 500})
    

def passwordcheck(password_check: str):
    if len(password_check) > 8:
        Confirmers.password_confirm = password_check
        # return {"password sucessfull" :  200}
        return True
    else:
        return ("Password must be 8char long!")



#--- This is where the routing is for the signup
@app.route("/register" , methods=["POST"])
def register():

    connect = conn
    
    cur = connect.cursor()

    data = request.get_json(cache=True)
    inpusername = data.get("username")
    # inpdate = str(data.get("dataofbirth"))
    inpemail = data.get("email")
    inppassword = data.get("password")

    # profile_url = data.get("profileurl")
    # cover_url = data.get("coverurl")
    

    validemail = emailchecker(inpemail)
    validname = usernamechecker(inpusername)
    validpassword = passwordcheck(inppassword)

    encryp_pass= bcrypt.generate_password_hash(password=inppassword).decode("utf-8")
    random_id = str(uuid.uuid4())
    print("This is the random id", random_id)
    # print("This is the email", Confirmers.username)

    # if Confirmers.username == "" :
    #     return {"Sorry your username is null": 310}
    # elif Confirmers.mail == "":
    #     return {"Sorry your Email is null": 311}
    # elif Confirmers.password_confirm == "":
    #     return {"Sorry your Password is null": 312}
    if not (validemail and validname and validpassword):
        errors = {}
        if not validname:
            errors["username"] = "Invalid username (min 5 chars)"
            return jsonify({"status": "error", "errors": errors}), 400
        if not validemail:
            errors["email"] = "Invalid email or too short"
            return jsonify({"status": "error", "errors": errors}), 400
        if not validpassword:
            errors["password"] = "Password must be > 8 chars"
            return jsonify({"status": "error", "errors": errors}), 400
        return jsonify({"status": "error", "errors": errors}), 400


    try:
        if connect.closed:
            connect = get_Connection()
            cur = connect.cursor()

        if not connect.closed:
            if (validemail and validname and validpassword) == True:
                cur.execute("""INSERT INTO chatmeusers (id , username , email , password)
                            VALUES (%s , %s , %s , %s ) """,
                            (random_id , inpusername , inpemail , encryp_pass))

                print("Username:", inpusername)
                print("Mail: ", inpemail)
                print("date: ", date)

        return jsonify({"status": "success", "username": inpusername, "email": inpemail , "password": encryp_pass})

    except psycopg2.IntegrityError as error:
        if "duplicate key value violates unique constraint" in str(error):
            return {"User Email Exist Already": 500}
        else :
            return jsonify({"error": f"Database integrity error: {str(error)}"}), 400
    except Exception as e:
        return jsonify({"error": f"Error from the tweet Backend: {str(e)}"}), 500

    finally:
        try:
            conn.commit()
        except Exception as error:
            return jsonify({"Commit Error 500":"Back"}), 500
  

#--- I kept this for so i can use python command to run it ---
if __name__ == "__main__":
    #--- To get the port from the env
    port = os.getenv('PORT', 5000)
    #--- TO run the code so i can debug 
    app.run(debug=True , host="0.0.0.0" , port=port)