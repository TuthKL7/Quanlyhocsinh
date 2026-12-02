
from flask import (
    flash,Blueprint,render_template,request,redirect,url_for,jsonify
)

from flask_login import (
    current_user,login_required,login_user,logout_user
)

from app.dao import (
    # Quản lý học sinh và lớp
    layDanhSachLop,layQuyDinh,themHocSinh,dieuChinhLopHocSinh,layHocSinhChuaCoLop,layHocSinhTheoLop,layLopTheoMa,themHocSinhVaoLop,

    # Thống kê
    layTongQuanGiaoVu,layTongQuanAdmin,layTongQuanGiaoVien,

    # Đăng nhập
    xacThucDangNhap,layRouteTheoVaiTro,

    # Quản lý môn học
    layDanhSachMonHoc,timKiemMonHoc,themMonHoc,capNhatMonHoc,xoaMonHoc,

    # Quản lý năm học
    layDanhSachNamHoc,layNamHocHienTai,layNamHocTheoMa,timKiemNamHoc,themNamHoc,capNhatNamHoc,xoaNamHoc,

    # Quản lý tài khoản
    layDanhSachTaiKhoan,taoTaiKhoanGiaoVien,taoTaiKhoanGiaoVu,capNhatTaiKhoan,xoaTaiKhoan,timKiemTaiKhoan,

    # Cập nhật quy định
    capNhatQuyDinh,

    # Quản lý điểm giáo viên
    layPhanCongGiaoVien,layHocSinhNhapDiem,luuDiemHocSinh,layBaoCaoDiemTrungBinhLop
)


main = Blueprint("main", __name__)


# ==================================================
# TRANG CHỦ
# ==================================================

@main.route("/")
def index():
    return render_template("index.html")


# ==================================================
# TRANG ĐĂNG NHẬP
# ==================================================

@main.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        matKhau = request.form.get("password", "")

        user, msg = xacThucDangNhap(email, matKhau)

        if user:
            login_user(user)
            flash(msg, "success")

            next_page = request.args.get("next")

            return redirect(
                next_page or url_for(layRouteTheoVaiTro(user))
            )

        flash(msg, "danger")

        return redirect(url_for("main.login"))

    return render_template("login.html")


# ==================================================
# ĐĂNG XUẤT
# ==================================================

@main.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Đã đăng xuất khỏi hệ thống.", "info")

    return redirect(url_for("main.login"))


# ==================================================
# TRANG ADMIN
# ==================================================

@main.route("/admin", methods=["GET", "POST"])
@login_required
def admin():

    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền truy cập trang quản trị.", "danger")
        return redirect(url_for("main.login"))

    thongKe = layTongQuanAdmin()

    dsNamHoc = layDanhSachNamHoc()

    namHocHienTai = layNamHocHienTai()

    # Tìm kiếm môn học
    tuKhoa = request.args.get("tuKhoa", "").strip()

    if tuKhoa:
        dsMonHoc = timKiemMonHoc(tuKhoa)
    else:
        dsMonHoc = layDanhSachMonHoc()

    # Tìm kiếm năm học
    tuKhoaNamHoc = request.args.get(
        "tuKhoaNamHoc", ""
    ).strip()

    if tuKhoaNamHoc:
        dsNamHoc = timKiemNamHoc(tuKhoaNamHoc)

    # Tìm kiếm tài khoản
    tuKhoaTaiKhoan = request.args.get(
        "tuKhoaTaiKhoan", ""
    ).strip()

    if tuKhoaTaiKhoan:
        dsTaiKhoan = timKiemTaiKhoan(tuKhoaTaiKhoan)
    else:
        dsTaiKhoan = layDanhSachTaiKhoan()

    return render_template(
        "admin.html",
        thongKe=thongKe,
        dsMonHoc=dsMonHoc,
        dsNamHoc=dsNamHoc,
        namHocHienTai=namHocHienTai,
        dsTaiKhoan=dsTaiKhoan,
        quyDinh=layQuyDinh()
    )


# ==================================================
# TRANG GIÁO VIÊN
# GIỮ NGUYÊN ROUTE CŨ
# ==================================================

@main.route("/teacher")
def teacher():

    maGiaoVien = None

    if (
        getattr(current_user, "is_authenticated", False)
        and getattr(current_user, "giaoVien", None)
    ):
        maGiaoVien = current_user.giaoVien.maGiaoVien

    else:
        maGiaoVien = request.args.get("maGiaoVien")

        if not maGiaoVien:
            flash(
                "Tài khoản này không thuộc quyền Giáo viên.",
                "danger"
            )
            return redirect(url_for("main.login"))

    thongKeGV = layTongQuanGiaoVien(maGiaoVien)

    return render_template(
        "teacher.html",
        thongKeGV=thongKeGV
    )


# ==================================================
# TRANG GIÁO VỤ
# ==================================================

@main.route("/staff", methods=["GET", "POST"])
def staff():

    maGiaoVu = None

    if (
        getattr(current_user, "is_authenticated", False)
        and getattr(current_user, "giaoVu", None)
    ):
        maGiaoVu = current_user.giaoVu.maGiaoVu

    else:
        maGiaoVu = request.args.get("maGiaoVu")

        if not maGiaoVu:
            flash(
                "Tài khoản này không thuộc quyền Giáo vụ.",
                "danger"
            )
            return redirect(url_for("main.login"))

    thongKe = layTongQuanGiaoVu()
    quyDinh = layQuyDinh()
    dsLop = layDanhSachLop()

    if request.method == "POST":

        ok, msg, _ = themHocSinh(request.form)

        flash(msg, "success" if ok else "danger")

        return redirect(url_for("main.staff"))

    return render_template(
        "staff.html",
        thongKe=thongKe,
        quyDinh=quyDinh,
        dsLop=dsLop
    )


# ==================================================
# QUẢN LÝ MÔN HỌC (ADMIN)
# ==================================================

@main.route("/admin/mon-hoc/them", methods=["POST"])
@login_required
def themMonHocAdmin():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    maMonHoc = request.form.get("maMonHoc")
    tenMonHoc = request.form.get("tenMonHoc")

    ok, msg = themMonHoc(maMonHoc, tenMonHoc)

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="subject-list")
    )


@main.route(
    "/admin/mon-hoc/sua/<string:maMonHoc>",
    methods=["POST"]
)
@login_required
def suaMonHocAdmin(maMonHoc):

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    tenMonHoc = request.form.get("tenMonHoc")

    ok, msg = capNhatMonHoc(maMonHoc, tenMonHoc)

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="subject-list")
    )


@main.route(
    "/admin/mon-hoc/xoa/<string:maMonHoc>",
    methods=["POST"]
)
@login_required
def xoaMonHocAdmin(maMonHoc):

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    ok, msg = xoaMonHoc(maMonHoc)

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="subject-list")
    )


@main.route("/admin/mon-hoc")
@login_required
def danhSachMonHoc():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền truy cập chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    return redirect(
        url_for("main.admin", page="subject-list")
    )


# ==================================================
# QUẢN LÝ NĂM HỌC (ADMIN)
# ==================================================

@main.route("/admin/nam-hoc/them", methods=["POST"])
@login_required
def themNamHocAdmin():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    maNamHoc = request.form.get("maNamHoc")
    tenNamHoc = request.form.get("tenNamHoc")
    ngayBatDau = request.form.get("ngayBatDau")
    ngayKetThuc = request.form.get("ngayKetThuc")

    ok, msg = themNamHoc(
        maNamHoc,
        tenNamHoc,
        ngayBatDau,
        ngayKetThuc
    )

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="year-list")
    )


@main.route(
    "/admin/nam-hoc/sua/<string:maNamHoc>",
    methods=["POST"]
)
@login_required
def suaNamHocAdmin(maNamHoc):

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    tenNamHoc = request.form.get("tenNamHoc")
    ngayBatDau = request.form.get("ngayBatDau")
    ngayKetThuc = request.form.get("ngayKetThuc")

    ok, msg = capNhatNamHoc(
        maNamHoc,
        tenNamHoc,
        ngayBatDau,
        ngayKetThuc
    )

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="year-list")
    )


@main.route(
    "/admin/nam-hoc/xoa/<string:maNamHoc>",
    methods=["POST"]
)
@login_required
def xoaNamHocAdmin(maNamHoc):

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    ok, msg = xoaNamHoc(maNamHoc)

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="year-list")
    )


@main.route("/admin/nam-hoc/tim-kiem")
@login_required
def timKiemNamHocAdmin():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    tuKhoaNamHoc = request.args.get(
        "tuKhoaNamHoc", ""
    ).strip()

    return redirect(
        url_for(
            "main.admin",
            page="year-search",
            tuKhoaNamHoc=tuKhoaNamHoc
        )
    )


@main.route("/admin/nam-hoc")
@login_required
def danhSachNamHoc():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền truy cập trang quản trị.",
            "danger"
        )
        return redirect(url_for("main.login"))

    return redirect(
        url_for("main.admin", page="year-list")
    )


# ==================================================
# QUẢN LÝ TÀI KHOẢN (ADMIN)
# ==================================================

@main.route(
    "/admin/tai-khoan/giao-vien/them",
    methods=["POST"]
)
@login_required
def themTaiKhoanGiaoVienAdmin():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    hoTen = request.form.get("hoTen")
    email = request.form.get("email")
    matKhau = request.form.get("matKhau")
    monGiangDay = request.form.get("monGiangDay")

    ok, msg = taoTaiKhoanGiaoVien(
        hoTen,
        email,
        matKhau,
        monGiangDay
    )

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="account-teacher")
    )


@main.route(
    "/admin/tai-khoan/giao-vu/them",
    methods=["POST"]
)
@login_required
def themTaiKhoanGiaoVuAdmin():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    hoTen = request.form.get("hoTen")
    email = request.form.get("email")
    matKhau = request.form.get("matKhau")

    ok, msg = taoTaiKhoanGiaoVu(
        hoTen,
        email,
        matKhau
    )

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="account-staff")
    )


@main.route(
    "/admin/tai-khoan/sua/<string:maNguoiDung>",
    methods=["POST"]
)
@login_required
def suaTaiKhoanAdmin(maNguoiDung):

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    hoTen = request.form.get("hoTen")
    email = request.form.get("email")
    matKhau = request.form.get("matKhau")

    ok, msg = capNhatTaiKhoan(
        maNguoiDung,
        hoTen,
        email,
        matKhau
    )

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="account-update")
    )


@main.route(
    "/admin/tai-khoan/xoa/<string:maNguoiDung>",
    methods=["POST"]
)
@login_required
def xoaTaiKhoanAdmin(maNguoiDung):

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    if current_user.maNguoiDung == maNguoiDung:
        flash(
            "Bạn không thể tự xóa tài khoản đang đăng nhập.",
            "danger"
        )
        return redirect(
            url_for("main.admin", page="account-delete")
        )

    ok, msg = xoaTaiKhoan(maNguoiDung)

    flash(msg, "success" if ok else "danger")

    return redirect(
        url_for("main.admin", page="account-list")
    )


@main.route("/admin/tai-khoan/tim-kiem")
@login_required
def timKiemTaiKhoanAdmin():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    tuKhoaTaiKhoan = request.args.get(
        "tuKhoaTaiKhoan", ""
    ).strip()

    return redirect(
        url_for(
            "main.admin",
            page="account-search",
            tuKhoaTaiKhoan=tuKhoaTaiKhoan
        )
    )


@main.route("/admin/tai-khoan")
@login_required
def danhSachTaiKhoanAdmin():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền truy cập trang quản trị.",
            "danger"
        )
        return redirect(url_for("main.login"))

    return redirect(
        url_for("main.admin", page="account-list")
    )


# ==================================================
# CÀI ĐẶT QUY ĐỊNH (ADMIN)
# ==================================================

@main.route(
    "/admin/quy-dinh/cap-nhat",
    methods=["POST"]
)
@login_required
def capNhatQuyDinhAdmin():

    if not getattr(current_user, "quanTriVien", None):
        flash(
            "Bạn không có quyền thực hiện chức năng này.",
            "danger"
        )
        return redirect(url_for("main.login"))

    maQuanTri = current_user.quanTriVien.maQuanTri

    tuoiToiThieu = request.form.get("tuoiToiThieu")
    tuoiToiDa = request.form.get("tuoiToiDa")
    siSoToiDa = request.form.get("siSoToiDa")

    ok, msg = capNhatQuyDinh(
        tuoiToiThieu,
        tuoiToiDa,
        siSoToiDa,
        maQuanTri
    )

    flash(msg, "success" if ok else "danger")

    page = request.form.get("page", "rule-min")

    if page not in ["rule-min", "rule-max", "rule-size"]:
        page = "rule-min"

    return redirect(
        url_for("main.admin", page=page)
    )


# ==================================================
# API GIÁO VIÊN - LẤY DANH SÁCH PHÂN CÔNG
# ==================================================

@main.route(
    "/teacher/api/phan-cong",
    methods=["GET"]
)
@login_required
def apiLayPhanCongGiaoVien():

    giaoVien = getattr(current_user, "giaoVien", None)

    if giaoVien is None:
        return jsonify({
            "success": False,
            "message": "Tài khoản không có quyền Giáo viên."
        }), 403

    try:
        danhSachPhanCong = layPhanCongGiaoVien(
            giaoVien.maGiaoVien
        )

        ketQua = []

        for pc in danhSachPhanCong:
            ketQua.append({
                "maPhanCong": pc.maPhanCong,
                "maLopHoc": pc.maLopHoc,
                "tenLop": (
                    pc.lopHoc.tenLop
                    if pc.lopHoc else ""
                ),
                "maMonHoc": pc.maMonHoc,
                "tenMonHoc": (
                    pc.monHoc.tenMonHoc
                    if pc.monHoc else ""
                ),
                "hocKy": pc.hocKy,
                "namHoc": pc.namHoc
            })

        return jsonify({
            "success": True,
            "data": ketQua
        })

    except Exception as e:
        print("Lỗi lấy phân công giáo viên:", e)

        return jsonify({
            "success": False,
            "message": "Không thể lấy danh sách phân công."
        }), 500


# ==================================================
# API GIÁO VIÊN - LẤY DANH SÁCH HỌC SINH NHẬP ĐIỂM
# ==================================================

@main.route(
    "/teacher/api/hoc-sinh",
    methods=["GET"]
)
@login_required
def apiLayHocSinhNhapDiem():

    giaoVien = getattr(current_user, "giaoVien", None)

    if giaoVien is None:
        return jsonify({
            "success": False,
            "message": "Tài khoản không có quyền Giáo viên."
        }), 403

    maPhanCong = request.args.get(
        "maPhanCong", ""
    ).strip()

    if not maPhanCong:
        return jsonify({
            "success": False,
            "message": "Vui lòng cung cấp mã phân công."
        }), 400

    try:
        danhSachHocSinh, thongBao = layHocSinhNhapDiem(
            giaoVien.maGiaoVien,
            maPhanCong
        )

        if danhSachHocSinh is None:
            return jsonify({
                "success": False,
                "message": thongBao or "Không tìm thấy phân công."
            }), 404

        return jsonify({
            "success": True,
            "data": danhSachHocSinh
        })

    except Exception as e:
        print("Lỗi lấy danh sách học sinh:", e)

        return jsonify({
            "success": False,
            "message": "Không thể lấy danh sách học sinh."
        }), 500


# ==================================================
# API GIÁO VIÊN - LƯU ĐIỂM HỌC SINH
# ==================================================

@main.route(
    "/teacher/api/luu-diem",
    methods=["POST"]
)
@login_required
def apiLuuDiemHocSinh():

    giaoVien = getattr(current_user, "giaoVien", None)

    if giaoVien is None:
        return jsonify({
            "success": False,
            "message": "Tài khoản không có quyền Giáo viên."
        }), 403

    duLieu = request.get_json(silent=True)

    if not isinstance(duLieu, dict):
        return jsonify({
            "success": False,
            "message": "Dữ liệu gửi lên không hợp lệ."
        }), 400

    maPhanCong = duLieu.get("maPhanCong")
    dsDiem = duLieu.get("dsDiem")

    if not maPhanCong:
        return jsonify({
            "success": False,
            "message": "Thiếu mã phân công."
        }), 400

    if not isinstance(dsDiem, list) or not dsDiem:
        return jsonify({
            "success": False,
            "message": "Danh sách điểm không hợp lệ hoặc đang trống."
        }), 400

    try:
        ketQua, thongBao = luuDiemHocSinh(
            giaoVien.maGiaoVien,
            maPhanCong,
            dsDiem
        )

        if not ketQua:
            return jsonify({
                "success": False,
                "message": thongBao or "Không thể lưu điểm."
            }), 400

        return jsonify({
            "success": True,
            "message": thongBao or "Lưu điểm thành công."
        })

    except ValueError as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 400

    except Exception as e:
        print("Lỗi lưu điểm:", e)

        return jsonify({
            "success": False,
            "message": "Đã xảy ra lỗi khi lưu điểm."
        }), 500

# ==================================================
# API GIÁO VIÊN - BÁO CÁO ĐIỂM TRUNG BÌNH LỚP
# ==================================================

@main.route(
    "/teacher/api/diem-trung-binh-lop",
    methods=["GET"]
)
@login_required
def apiDiemTrungBinhLop():

    giaoVien = getattr(current_user, "giaoVien", None)

    if giaoVien is None:
        return jsonify({
            "success": False,
            "message": "Tài khoản không có quyền Giáo viên."
        }), 403

    maLopHoc = request.args.get("maLopHoc", "").strip()
    namHoc = request.args.get("namHoc", "").strip()

    if not maLopHoc or not namHoc:
        return jsonify({
            "success": False,
            "message": "Vui lòng chọn lớp và năm học."
        }), 400

    try:
        baoCao, thongBao = layBaoCaoDiemTrungBinhLop(
            giaoVien.maGiaoVien,
            maLopHoc,
            namHoc
        )

        if baoCao is None:
            return jsonify({
                "success": False,
                "message": thongBao
            }), 404

        return jsonify({
            "success": True,
            "data": baoCao
        })

    except Exception as e:
        print("Lỗi báo cáo điểm trung bình lớp:", e)

        return jsonify({
            "success": False,
            "message": "Không thể lấy báo cáo điểm trung bình lớp."
        }), 500
