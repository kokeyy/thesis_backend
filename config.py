from flask import Flask 
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager
import os

app = Flask(__name__)
CORS(app, resources={r'/*': {'origins': '*'}})

db_url = os.environ.get('DATABASE_URL')
# app.config["SQLALCHEMY_DATABASE_URI"] = 'sqlite:///animofinal_dbv3.db'

if db_url and db_url.startswith("mysql://"):
    db_url = db_url.replace("mysql://", "mysql+pymysql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = 'ellison_and_friends'

jwt = JWTManager(app)
db = SQLAlchemy(app)