from flask import Flask 
import os
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager

app = Flask(__name__)
CORS(app, resources={r'/*': {'origins': '*'}})

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get('DATABASE_URL')

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = 'ellison_and_friends'

jwt = JWTManager(app)
db = SQLAlchemy(app)