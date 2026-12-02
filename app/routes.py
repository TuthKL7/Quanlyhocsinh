from flask import flash, Blueprint, render_template, request, redirect, url_for
from app.dao import layDanhSachLop, layQuyDinh, themHocSinh,layDanhSachLop,layQuyDinh,layTongQuanGiaoVu, layTongQuanAdmin, layTongQuanGiaoVien, xacThucDangNhap, layRouteTheoVaiTro
from flask_login import current_user, login_required, login_user, logout_user


main = Blueprint('main', __name__)


#Trang chủ
@main.route('/')
def index():
    return render_template('index.html')

#Trang đăng nhập
@main.route('/login',methods=["GET", "POST"])
def login():

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        matKhau = request.form.get("password", "")

        user, msg = xacThucDangNhap(email, matKhau)
        if user:
            login_user(user)
            flash(msg, "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for(layRouteTheoVaiTro(user)))

        flash(msg, "danger")
        return redirect(url_for("main.login"))

    return render_template('login.html')

@main.route("/logout")
@login_required
def logout():
  logout_user()
  flash("Đã đăng xuất khỏi hệ thống.", "info")
  return redirect(url_for("main.login"))

#Trang admin
@main.route("/admin", methods=["GET","POST"])
def admin():
    maQuanTri = None
    if getattr(current_user, "is_authenticated", False) and getattr(current_user, "quanTriVien", None):
        maQuanTri = current_user.quanTriVien.maQuanTri
    else:
        maQuanTri = request.args.get("maQuanTri")
        if not maQuanTri:
            flash("Tài khoản này không thuộc quyền Quản trị viên.", "danger")
            return redirect(url_for("main.login"))
    thongKe=layTongQuanAdmin()
    return render_template("admin.html",thongKe=thongKe)

#Trang teacher
@main.route("/teacher")
def teacher():
    maGiaoVien = getattr(current_user, "giaoVien", None)
    if getattr(current_user, "is_authenticated", False) and getattr(current_user, "giaoVien", None):
        maGiaoVien = current_user.giaoVien.maGiaoVien
    else:
        maGiaoVien = request.args.get("maGiaoVien")
        if not maGiaoVien:
            flash("Tài khoản này không thuộc quyền Giáo viên.", "danger")
            return redirect(url_for("main.login"))

    thongKeGV = layTongQuanGiaoVien(maGiaoVien)
    return render_template("teacher.html", thongKeGV=thongKeGV)

#Trang staff
@main.route("/staff", methods=["GET","POST"])
def staff():
    maGiaoVu = None
    if getattr(current_user, "is_authenticated", False) and getattr(current_user, "giaoVu", None):
        maGiaoVu = current_user.giaoVu.maGiaoVu
    else:
        maGiaoVu = request.args.get("maGiaoVu")
        if not maGiaoVu:
            flash("Tài khoản này không thuộc quyền Giáo vụ.", "danger")
            return redirect(url_for("main.login"))
    thongKe=layTongQuanGiaoVu()
    quyDinh = layQuyDinh()
    dsLop = layDanhSachLop()

    if request.method == "POST":
        ok, msg, _ = themHocSinh(request.form)
        flash(msg, "success" if ok else "danger")
        return redirect(url_for("main.staff"))
    return render_template("staff.html", thongKe=thongKe, quyDinh=quyDinh, dsLop=dsLop)

@main.route("/staff", methods=["GET", "POST"])
def create_class():
    if request.method == "POST":
        khoi = request.form.get("khoi", type=int)
        ten_lop = request.form.get("tenLop", "")
        si_so_toi_da = request.form.get("siSoToiDa", type=int, default=40)

        ok, msg = taoLopHocMoi(khoi, ten_lop, si_so_toi_da)
        flash(msg, "success" if ok else "danger")
        return redirect(url_for("main.create_class", tab="create-class"))

    ds_lop = layDanhSachLopHienThi()
    return render_template("staff.html", dsLop=ds_lop,)
