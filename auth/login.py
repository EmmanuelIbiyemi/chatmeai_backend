from flask import Flask , request , jsonify , make_response 
from functools import wraps

#--- This is for the jwt
import jwt
from datetime import timedelta, timezone , datetime

from index import db_table
from modelsdb.db_tables import User
    
### for the bycrpt
from flask_bcrypt import Bcrypt

import psycopg2 
import os
from dotenv import load_dotenv



load_dotenv()

app = Flask(__name__)
bcrypt = Bcrypt(app=app)
app.config['SECRET_KEY'] = str(os.getenv("SECRET_KEY"))


#-- This is for the getting the connection

from connection.connect_db import get_Connection
conn =  get_Connection()
    

class Confirmers():
    def __init__(self):
        self.username: str = ""
        self.mail: str = ""
        self.password_confirm: str = ""
        self.confirm_hash: str = ""

confirmers = Confirmers()


def emailchecker(email: str):
    check : bool = False
    if len(email) > 13:
        print("Email is more than 13 characters", email)
        if "@" in email and ".com" in email and "mail" in email:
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
    
# def usernamechecker(username_check: str):
#     try:
#         if len(username_check) > 4:
#             # return {"user sucessfull" :  200}
#             return True
#         else:
#             return ("This is not a valid username!")
#     except:
#         return jsonify({"username error: ", 500})
    

def passwordcheck(password_check: str):
    if len(password_check) > 8:
        Confirmers.password_confirm = password_check
        # return {"password sucessfull" :  200}
        return True
    elif len(password_check) < 8:
        return False
    else:
        return ("Password can't be added")
    


# Token required decorator 
# This is a function for the jwt verification and decoding

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization')
        token = auth.split("Bearer ")[-1]

        if not token:
            return jsonify({'message': 'Token is missing!'}), 401

        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            email = data.get('email')

            user_row = db_table.session.query(
                User.id,
                User.username,
                User.email,
            ).filter(User.email == email).first()
           
            
            #--- This is to get the payload and give it to jwt
            user_info={
                'username':user_row[1],
                'email':user_row[2],
                'id':user_row[0],
            }

            if not user_info:
                return jsonify({'message': 'Token payload is missing user detials!'}), 401
            from flask import g
            g.user_info = user_info


        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'User Token Expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'messgae': 'Token is missing'}) , 401
        except Exception as e:
            return jsonify({'message': 'Token is invalid!', 'e':str(e)}), 401
        return f(*args, **kwargs)

    return decorated


@app.route("/login" , methods=["POST"])
def logindb():

    data = request.get_json(force=True, cache=True )

    #--- To get the values of email and password
    email = data.get("email")
    password = data.get("password")


    emailchecker(email=email)
    passwordcheck(password_check=password)

    # print("Password",confirmers.confirm_hash)

    try:
        print("Email",confirmers.mail)

        # cur.execute("""SELECT username , passwordacc , email FROM x_db WHERE email=%s""",
        #             (confirmers.mail,))
        
        # result = cur.fetchone()

        user = db_table.session.query(
            User.username,
            User.passwordacc,
            User.email
        ).filter(User.email == confirmers.mail).first()

        # conn.commit()
        #--- This is to assign the username to the logged in one
        confirmers.username = user[0]
        confirmers.confirm_hash = user[1]

        token = jwt.encode({
                            'email': confirmers.mail, 
                            'exp': datetime.now(timezone.utc) + timedelta(minutes=45)
                            },
                            app.config['SECRET_KEY'], 
                            algorithm="HS256")
        if isinstance(token, bytes):
            token = token.decode('utf-8')
        
        response = make_response(jsonify({'message': 'Login successful'}), 200)
        response.set_cookie('jwt_token', token, 
                            httponly=True, 
                            max_age=2700,
                            secure=True,
                            samesite='Lax')
        

        # return token
        
        password_match = bcrypt.check_password_hash(pw_hash=confirmers.confirm_hash , password=confirmers.password_confirm)

        # print("Hashed Password: ", confirmers.confirm_hash)
        if user and password_match:
            return {
                    'user':{
                    'username':user[0],
                    'email': user[2], 
                    },
                    'Welcome Back':200,
                    'token':token,
                   }
        elif not user or not password_match:
            return jsonify({"Error":"Wrong User Infomation"}),404
        elif not user:
            return jsonify({"Error":"User not found"}),500
        else :
            return jsonify({"Error":"Error in backendcodebase"}), 500

    except Exception as e:
        db_table.session.rollback()
        if "object is not subscriptable" in str(e):
            return ({"Error": "Invalid data format", "message":"User Not found"}), 400
        return (f"fatal Error when selecting {str(e)}"), 500


if __name__ == "__main__":
    print("Login Backend Started")
    #--- To get the port from the env
    port = os.getenv('PORT', 5000)
    #--- TO run the code so i can debug 
    app.run(debug=True , host="0.0.0.0" , port=port)
