from flask import Blueprint, render_template

main = Blueprint('main', __name__)


#Trang chủ
@main.route('/')
def index():
    return render_template('index.html')
#Trang đăng nhập
@main.route('/login')
def login():
    return render_template('login.html')
#Trang admin

@main.route("/admin")
def admin():
    return render_template("admin.html")
#Trang teacher

@main.route("/teacher")
def teacher():
    return render_template("teacher.html")
#Trang staff
@main.route("/staff")
def staff():
    return render_template("staff.html")