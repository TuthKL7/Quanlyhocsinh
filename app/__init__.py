from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager



app = Flask(__name__)

app.secret_key = "BG\xeb\xdd\t\xf1\x93\xbeWp\xbb\xffla V"
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:123456@localhost/quan_ly_hoc_sinh_db?charset=utf8"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = True

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = "main.login"
#admin = Admin(app=app, name='QUẢN LÝ HỌC SINH'  )

from app.routes import main

from app.models import NguoiDung

@login.user_loader
def load_user(user_id):
  return NguoiDung.query.filter_by(maNguoiDung=user_id).first()
app.register_blueprint(main)    
