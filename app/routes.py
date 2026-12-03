from flask import (
    flash, Blueprint, render_template, request,
    redirect, url_for, jsonify, send_file
)
from app.models import PhanCongGiangDay, LopHoc, MonHoc, HocSinh,Diem
from io import BytesIO

from flask_login import (
    current_user, login_required, login_user, logout_user
)

from app.dao import (
    # Quản lý học sinh và lớp
    layDanhSachLop, layQuyDinh, themHocSinh, dieuChinhLopHocSinh,
    layHocSinhChuaCoLop, layHocSinhTheoLop, layLopTheoMa,
    themHocSinhVaoLop, lapBaoCaoTongKetMonHoc,

    # Quản lý báo cáo tổng kết môn học
    luuBaoCaoTongKetMonHoc,
    layDanhSachBaoCaoTongKetMonHoc,
    layBaoCaoTongKetMonHocTheoMa,

    # Thống kê
    layTongQuanGiaoVu, layTongQuanAdmin, layTongQuanGiaoVien,

    # Đăng nhập
    xacThucDangNhap, layRouteTheoVaiTro,

    # Quản lý môn học
    layDanhSachMonHoc, timKiemMonHoc, themMonHoc,
    capNhatMonHoc, xoaMonHoc,

    # Quản lý năm học
    layDanhSachNamHoc, layNamHocHienTai, layNamHocTheoMa,
    timKiemNamHoc, themNamHoc, capNhatNamHoc, xoaNamHoc,

    # Quản lý tài khoản
    layDanhSachTaiKhoan, taoTaiKhoanGiaoVien,
    taoTaiKhoanGiaoVu, capNhatTaiKhoan,
    xoaTaiKhoan, timKiemTaiKhoan,

    # Cập nhật quy định
    capNhatQuyDinh,

    # Quản lý điểm giáo viên
    layPhanCongGiaoVien, layHocSinhNhapDiem,
    luuDiemHocSinh, layBaoCaoDiemTrungBinhLop
)

main = Blueprint("main", __name__)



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


# ==============================
# TRANG QUẢN TRỊ ADMIN
# ==============================

@main.route("/admin", methods=["GET", "POST"])
@login_required
def admin():
    # Kiểm tra quyền quản trị viên
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền truy cập trang quản trị.", "danger")
        return redirect(url_for("main.login"))

    thongKe = layTongQuanAdmin()

    # Lấy từ khóa tìm kiếm
    tuKhoa = request.args.get("tuKhoa", "").strip()
    tuKhoaNamHoc = request.args.get("tuKhoaNamHoc", "").strip()

    # Danh sách môn học
    if tuKhoa:
        dsMonHoc = timKiemMonHoc(tuKhoa)
    else:
        dsMonHoc = layDanhSachMonHoc()

    # Danh sách năm học
    if tuKhoaNamHoc:
        dsNamHoc = timKiemNamHoc(tuKhoaNamHoc)
    else:
        dsNamHoc = layDanhSachNamHoc()

    # Năm học hiện tại
    namHocHienTai = layNamHocHienTai()

    # Danh sách tài khoản
    tuKhoaTaiKhoan = request.args.get(
        "tuKhoaTaiKhoan", ""
    ).strip()

    if tuKhoaTaiKhoan:
        dsTaiKhoan = timKiemTaiKhoan(tuKhoaTaiKhoan)
    else:
        dsTaiKhoan = layDanhSachTaiKhoan()

    # Quy định hiện tại
    quyDinh = layQuyDinh()
    # Lấy danh sách các báo cáo đã lưu
    dsBaoCao = layDanhSachBaoCaoTongKetMonHoc()
    # Lấy danh sách các báo cáo đã lưu
    dsBaoCao = layDanhSachBaoCaoTongKetMonHoc()
    return render_template(
        "admin.html",
        thongKe=thongKe,
        dsMonHoc=dsMonHoc,
        dsNamHoc=dsNamHoc,
        namHocHienTai=namHocHienTai,
        dsTaiKhoan=dsTaiKhoan,
        quyDinh=quyDinh,
        dsBaoCao=dsBaoCao
    )
# ============================================
# LẬP VÀ LƯU BÁO CÁO TỔNG KẾT MÔN HỌC
# ============================================

@main.route("/admin/bao-cao/tao", methods=["POST"])
@login_required
def taoBaoCaoTongKet():
    # Kiểm tra quyền quản trị viên
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện chức năng này.", "danger")
        return redirect(url_for("main.login"))

    # Lấy năm học và môn học từ form
    maNamHoc = request.form.get("maNamHocBaoCao", "").strip()
    maMonHoc = request.form.get("maMonHocBaoCao", "").strip()

    if not maNamHoc or not maMonHoc:
        flash("Vui lòng chọn năm học và môn học.", "danger")
        return redirect(url_for("main.admin", page="report-create"))

    # Tạo dữ liệu báo cáo
    duLieuBaoCao = lapBaoCaoTongKetMonHoc(
        maNamHoc,
        maMonHoc
    )

    if not duLieuBaoCao:
        flash("Không thể lập báo cáo. Vui lòng kiểm tra dữ liệu điểm.", "danger")
        return redirect(url_for("main.admin", page="report-create"))

    # Lưu báo cáo vào database
    thanhCong, thongBao = luuBaoCaoTongKetMonHoc(
        maNamHoc,
        maMonHoc,
        duLieuBaoCao
    )

    flash(thongBao, "success" if thanhCong else "danger")

    # Chuyển đến danh sách báo cáo
    return redirect(url_for("main.admin", page="report-list"))
# ============================================
# XUẤT BÁO CÁO TỔNG KẾT MÔN HỌC
# ============================================

@main.route("/admin/bao-cao/xuat", methods=["POST"])
@login_required
def xuatBaoCaoTongKet():

    # Kiểm tra quyền quản trị viên
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền xuất báo cáo.", "danger")
        return redirect(url_for("main.login"))

    # Lấy thông tin từ form
    maBaoCao = request.form.get("maBaoCao", "").strip()
    dinhDang = request.form.get("dinhDang", "").strip()

    if not maBaoCao:
        flash("Vui lòng chọn báo cáo cần xuất.", "danger")
        return redirect(url_for("main.admin", page="report-export"))

    # Lấy báo cáo đã lưu trong database
    ketQua = layBaoCaoTongKetMonHocTheoMa(maBaoCao)

    if not ketQua:
        flash("Không tìm thấy báo cáo cần xuất.", "danger")
        return redirect(url_for("main.admin", page="report-export"))

    thongTin = ketQua["thongTin"]
    duLieu = ketQua["duLieu"]

    tenNamHoc = thongTin.namHocObj.tenNamHoc
    tenMonHoc = thongTin.monHocObj.tenMonHoc

    # ========================================
    # XUẤT FILE EXCEL
    # ========================================

    if dinhDang == "excel":

        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Bao cao tong ket"

        # Tiêu đề báo cáo
        sheet.append(["BÁO CÁO TỔNG KẾT MÔN HỌC"])
        sheet.append(["Năm học:", tenNamHoc])
        sheet.append(["Môn học:", tenMonHoc])
        sheet.append(["Mã báo cáo:", maBaoCao])
        sheet.append([])

        # Thống kê tổng quan
        sheet.append(["TỔNG KẾT"])
        sheet.append(["Tổng số học sinh", duLieu["tongHocSinh"]])
        sheet.append(["Số học sinh đạt", duLieu["soHocSinhDat"]])
        sheet.append(["Số học sinh chưa đạt", duLieu["soHocSinhChuaDat"]])
        sheet.append([
            "Số học sinh chưa có điểm",
            duLieu["soHocSinhChuaCoDiem"]
        ])
        sheet.append(["Tỷ lệ đạt (%)", duLieu["tyLeDat"]])
        sheet.append(["Điểm qua môn", duLieu["diemQuaMon"]])
        sheet.append([])

        # Bảng kết quả học tập
        sheet.append([
            "STT",
            "Mã học sinh",
            "Họ tên",
            "Lớp",
            "Điểm trung bình",
            "Kết quả"
        ])

        for i, hs in enumerate(duLieu["danhSach"], start=1):
            sheet.append([
                i,
                hs["maHocSinh"],
                hs["hoTen"],
                hs["tenLop"],
                hs["diemTrungBinh"],
                hs["ketQua"]
            ])

        # Định dạng tiêu đề
        sheet.merge_cells("A1:F1")
        sheet["A1"].font = Font(bold=True, size=16)
        sheet["A1"].alignment = Alignment(horizontal="center")

        for cell in sheet[14]:
            cell.font = Font(bold=True)

        # Điều chỉnh độ rộng cột
        doRongCot = {
            "A": 10,
            "B": 20,
            "C": 25,
            "D": 15,
            "E": 20,
            "F": 20
        }

        for cot, doRong in doRongCot.items():
            sheet.column_dimensions[cot].width = doRong

        # Lưu file vào bộ nhớ
        fileExcel = BytesIO()
        workbook.save(fileExcel)
        fileExcel.seek(0)

        return send_file(
            fileExcel,
            as_attachment=True,
            download_name=f"Bao_cao_{maBaoCao}.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    # ========================================
    # XUẤT FILE PDF
    # ========================================

    elif dinhDang == "pdf":

        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        )
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        import os

        filePDF = BytesIO()

        # Tạo file PDF khổ ngang
        pdf = SimpleDocTemplate(
            filePDF,
            pagesize=landscape(A4),
            rightMargin=1.5 * cm,
            leftMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm
        )

        styles = getSampleStyleSheet()

        # Đăng ký font Arial để hiển thị tiếng Việt
        fontPath = r"C:\Windows\Fonts\arial.ttf"

        if not os.path.exists(fontPath):
            flash("Không tìm thấy font Arial để xuất PDF tiếng Việt.", "danger")
            return redirect(url_for("main.admin", page="report-export"))

        if "ArialVietnamese" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont("ArialVietnamese", fontPath)
            )

        tieuDe = ParagraphStyle(
            "TieuDeBaoCao",
            parent=styles["Title"],
            fontName="ArialVietnamese",
            alignment=TA_CENTER,
            fontSize=16
        )

        noiDung = ParagraphStyle(
            "NoiDungBaoCao",
            parent=styles["Normal"],
            fontName="ArialVietnamese",
            fontSize=9
        )

        noiDungDam = ParagraphStyle(
            "NoiDungDam",
            parent=noiDung,
            fontSize=10
        )

        elements = []

        elements.append(
            Paragraph("BÁO CÁO TỔNG KẾT MÔN HỌC", tieuDe)
        )
        elements.append(Spacer(1, 0.4 * cm))

        elements.append(
            Paragraph(f"Năm học: {tenNamHoc}", noiDung)
        )
        elements.append(
            Paragraph(f"Môn học: {tenMonHoc}", noiDung)
        )
        elements.append(
            Paragraph(f"Mã báo cáo: {maBaoCao}", noiDung)
        )
        elements.append(Spacer(1, 0.4 * cm))

        elements.append(
            Paragraph("TỔNG KẾT", noiDungDam)
        )

        thongKePDF = [
            ["Nội dung", "Số liệu"],
            ["Tổng số học sinh", str(duLieu["tongHocSinh"])],
            ["Số học sinh đạt", str(duLieu["soHocSinhDat"])],
            ["Số học sinh chưa đạt", str(duLieu["soHocSinhChuaDat"])],
            [
                "Số học sinh chưa có điểm",
                str(duLieu["soHocSinhChuaCoDiem"])
            ],
            ["Tỷ lệ đạt", f'{duLieu["tyLeDat"]}%'],
            ["Điểm qua môn", str(duLieu["diemQuaMon"])]
        ]

        bangThongKe = Table(thongKePDF, colWidths=[7 * cm, 4 * cm])

        bangThongKe.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "ArialVietnamese"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))

        elements.append(bangThongKe)
        elements.append(Spacer(1, 0.5 * cm))

        # Bảng kết quả học tập
        bangDuLieu = [[
            "STT",
            "Mã học sinh",
            "Họ tên",
            "Lớp",
            "Điểm trung bình",
            "Kết quả"
        ]]

        for i, hs in enumerate(duLieu["danhSach"], start=1):
            bangDuLieu.append([
                str(i),
                str(hs["maHocSinh"]),
                str(hs["hoTen"]),
                str(hs["tenLop"]),
                str(hs["diemTrungBinh"])
                if hs["diemTrungBinh"] is not None
                else "Chưa có điểm",
                str(hs["ketQua"])
            ])

        bangKetQua = Table(
            bangDuLieu,
            repeatRows=1,
            colWidths=[
                1.2 * cm,
                3 * cm,
                5 * cm,
                2.5 * cm,
                3.5 * cm,
                3.5 * cm
            ]
        )

        bangKetQua.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "ArialVietnamese"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))

        elements.append(bangKetQua)

        pdf.build(elements)

        filePDF.seek(0)

        return send_file(
            filePDF,
            as_attachment=True,
            download_name=f"Bao_cao_{maBaoCao}.pdf",
            mimetype="application/pdf"
        )

    else:
        flash("Định dạng file không hợp lệ.", "danger")
        return redirect(url_for("main.admin", page="report-export"))
#Trang teacher
@main.route("/teacher")
def teacher():
    maGiaoVien = None
    if getattr(current_user, "is_authenticated", False) and getattr(current_user, "giaoVien", None):
        maGiaoVien = current_user.giaoVien.maGiaoVien
    else:
        maGiaoVien = request.args.get("maGiaoVien")
        if not maGiaoVien:
            flash("Tài khoản này không thuộc quyền Giáo viên.", "danger")
            return redirect(url_for("main.login"))

    thongKeGV = layTongQuanGiaoVien(maGiaoVien)
    return render_template("teacher.html", thongKeGV=thongKeGV)


# =====================================================
# API 1: LẤY DANH SÁCH PHÂN CÔNG CỦA GIÁO VIÊN
# =====================================================


@main.route("/teacher/api/phan-cong", methods=["GET"])
def apiPhanCongGiaoVien():

    # 1. Kiểm tra tài khoản giáo viên
    if (
        not current_user.is_authenticated
        or not getattr(current_user, "giaoVien", None)
    ):
        return jsonify({
            "success": False,
            "message": "Bạn không có quyền truy cập."
        }), 401

    # 2. Lấy mã giáo viên
    maGiaoVien = current_user.giaoVien.maGiaoVien

    # 3. Lấy danh sách phân công
    dsPhanCong = layPhanCongGiaoVien(maGiaoVien)

    ketQua = []

    # 4. Tạo dữ liệu trả về
    for pc in dsPhanCong:

        lop = LopHoc.query.filter_by(
            maLopHoc=pc.maLopHoc
        ).first()

        mon = MonHoc.query.filter_by(
            maMonHoc=pc.maMonHoc
        ).first()

        ketQua.append({
            "maPhanCong": pc.maPhanCong,
            "maLopHoc": pc.maLopHoc,
            "tenLop": lop.tenLop if lop else "",
            "maMonHoc": pc.maMonHoc,
            "tenMonHoc": mon.tenMonHoc if mon else "",
            "hocKy": pc.hocKy,
            "namHoc": pc.namHoc
        })

    # 5. Trả kết quả JSON
    return jsonify({
        "success": True,
        "data": ketQua
    })



# =====================================================
# API 2: LẤY HỌC SINH VÀ ĐIỂM THEO PHÂN CÔNG
# =====================================================

@main.route("/teacher/api/hoc-sinh", methods=["GET"])
def apiHocSinhNhapDiem():

    if not current_user.is_authenticated or not getattr(current_user, "giaoVien", None):
        return jsonify({
            "success": False,
            "message": "Bạn không có quyền truy cập."
        }), 401

    maGiaoVien = current_user.giaoVien.maGiaoVien
    maPhanCong = request.args.get("maPhanCong")

    if not maPhanCong:
        return jsonify({
            "success": False,
            "message": "Vui lòng chọn phân công giảng dạy."
        }), 400

    # Kiểm tra phân công có thuộc giáo viên đang đăng nhập không
    phanCong = PhanCongGiangDay.query.filter_by(
        maPhanCong=maPhanCong,
        maGiaoVien=maGiaoVien
    ).first()

    if not phanCong:
        return jsonify({
            "success": False,
            "message": "Không tìm thấy phân công hoặc bạn không có quyền."
        }), 403

    dsHocSinh = layHocSinhNhapDiem(maPhanCong)

    return jsonify({
        "success": True,
        "data": dsHocSinh
    })


# =====================================================
# API 3: LƯU ĐIỂM HỌC SINH
# =====================================================

@main.route("/teacher/api/luu-diem", methods=["POST"])
def apiLuuDiemHocSinh():

    if not current_user.is_authenticated or not getattr(current_user, "giaoVien", None):
        return jsonify({
            "success": False,
            "message": "Bạn không có quyền truy cập."
        }), 401

    maGiaoVien = current_user.giaoVien.maGiaoVien

    duLieu = request.get_json(silent=True) or {}

    maPhanCong = duLieu.get("maPhanCong")
    dsDiem = duLieu.get("dsDiem")

    if not maPhanCong or not isinstance(dsDiem, list):
        return jsonify({
            "success": False,
            "message": "Dữ liệu gửi lên không hợp lệ."
        }), 400

    # Kiểm tra phân công thuộc giáo viên hiện tại
    phanCong = PhanCongGiangDay.query.filter_by(
        maPhanCong=maPhanCong,
        maGiaoVien=maGiaoVien
    ).first()

    if not phanCong:
        return jsonify({
            "success": False,
            "message": "Bạn không có quyền nhập điểm cho phân công này."
        }), 403

    # Gọi DAO lưu điểm
    thanhCong, thongBao = luuDiemHocSinh(
        maPhanCong,
        dsDiem
    )

    if not thanhCong:
        return jsonify({
            "success": False,
            "message": thongBao
        }), 400

    return jsonify({
        "success": True,
        "message": thongBao
    })



# =====================================================
# API 4: BÁO CÁO ĐIỂM TRUNG BÌNH CẢ LỚP
# =====================================================

@main.route("/teacher/api/diem-trung-binh-lop", methods=["GET"])
def apiDiemTrungBinhLop():

    # Kiểm tra quyền giáo viên
    if not current_user.is_authenticated or not getattr(current_user, "giaoVien", None):
        return jsonify({
            "success": False,
            "message": "Bạn không có quyền truy cập."
        }), 401

    maGiaoVien = current_user.giaoVien.maGiaoVien

    tenLop = request.args.get("tenLop", "").strip()
    namHoc = request.args.get("namHoc", "").strip()

    if not tenLop or not namHoc:
        return jsonify({
            "success": False,
            "message": "Vui lòng chọn lớp và năm học."
        }), 400

    # Tìm đúng lớp theo tên lớp và tên năm học
    dsLop = LopHoc.query.filter_by(
        tenLop=tenLop
    ).all()

    lop = None

    for item in dsLop:
        if item.namHoc and item.namHoc.tenNamHoc == namHoc:
            lop = item
            break

    if not lop:
        return jsonify({
            "success": False,
            "message": "Không tìm thấy lớp trong năm học đã chọn."
        }), 404

    maLopHoc = lop.maLopHoc

    # Kiểm tra giáo viên có được phân công dạy lớp này
    phanCongCuaGV = PhanCongGiangDay.query.filter_by(
        maGiaoVien=maGiaoVien,
        maLopHoc=maLopHoc,
        namHoc=namHoc
    ).first()

    if not phanCongCuaGV:
        return jsonify({
            "success": False,
            "message": "Bạn không được phân công giảng dạy lớp này trong năm học đã chọn."
        }), 403

    # Lấy toàn bộ học sinh của lớp
    dsHocSinh = (
        HocSinh.query
        .filter_by(maLopHoc=maLopHoc)
        .order_by(HocSinh.hoTen.asc())
        .all()
    )

    # Lấy tất cả phân công môn học của lớp trong năm học
    dsPhanCong = PhanCongGiangDay.query.filter_by(
        maLopHoc=maLopHoc,
        namHoc=namHoc
    ).all()

    ketQua = []

    for hs in dsHocSinh:

        dsDiemHK1 = []
        dsDiemHK2 = []

        # Duyệt từng môn học được phân công trong lớp
        for pc in dsPhanCong:

            # Lấy điểm của học sinh theo từng phân công
            dsDiem = (
                Diem.query
                .filter_by(
                    maHocSinh=hs.maHocSinh,
                    maPhanCong=pc.maPhanCong
                )
                .all()
            )

            diem15P = []
            diem1T = []
            diemThi = []

            for diem in dsDiem:

                if diem.loaiDiem == "15P":
                    diem15P.append(diem.giaTri)

                elif diem.loaiDiem == "1T":
                    diem1T.append(diem.giaTri)

                elif diem.loaiDiem == "THI":
                    diemThi.append(diem.giaTri)

            # Chỉ tính điểm môn khi có đủ 3 loại điểm
            if not diem15P or not diem1T or not diemThi:
                continue

            dtb15P = sum(diem15P) / len(diem15P)
            dtb1T = sum(diem1T) / len(diem1T)
            dtbThi = sum(diemThi) / len(diemThi)

            # Công thức tính điểm trung bình môn
            dtbMon = (
                dtb15P + dtb1T * 2 + dtbThi * 3
            ) / 6

            # Phân loại theo học kỳ
            if pc.hocKy == 1:
                dsDiemHK1.append(dtbMon)

            elif pc.hocKy == 2:
                dsDiemHK2.append(dtbMon)

        # Tính điểm trung bình học kỳ
        diemTBHK1 = (
            round(sum(dsDiemHK1) / len(dsDiemHK1), 2)
            if dsDiemHK1 else None
        )

        diemTBHK2 = (
            round(sum(dsDiemHK2) / len(dsDiemHK2), 2)
            if dsDiemHK2 else None
        )

        ketQua.append({
            "maHocSinh": hs.maHocSinh,
            "hoTen": hs.hoTen,
            "tenLop": lop.tenLop,
            "diemTBHK1": diemTBHK1,
            "diemTBHK2": diemTBHK2
        })

    return jsonify({
        "success": True,
        "data": {
            "tenLop": lop.tenLop,
            "namHoc": namHoc,
            "dsHocSinh": ketQua
        }
    })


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


# ==============================
# THÊM MÔN HỌC - ADMIN
# ==============================

@main.route('/admin/mon-hoc/them', methods=['POST'])
@login_required
def themMonHocAdmin():
    maMonHoc = request.form.get('maMonHoc')
    tenMonHoc = request.form.get('tenMonHoc')

    if not maMonHoc or not tenMonHoc:
        flash('Vui lòng nhập đầy đủ mã và tên môn học.', 'danger')
        return redirect(url_for('main.admin', page='subject-list'))

    try:
        thanhCong, thongBao = themMonHoc(
            maMonHoc.strip(),
            tenMonHoc.strip()
        )

        if thanhCong:
            flash(thongBao, 'success')
        else:
            flash(thongBao, 'danger')

    except Exception as e:
        flash(f'Lỗi thêm môn học: {str(e)}', 'danger')

    return redirect(url_for('main.admin'))


# ==============================
# SỬA MÔN HỌC - ADMIN
# ==============================

@main.route('/admin/mon-hoc/sua/<maMonHoc>', methods=['POST'])
@login_required
def suaMonHocAdmin(maMonHoc):
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='subject-list'))

    tenMonHoc = request.form.get("tenMonHoc", "").strip()

    try:
        thanhCong, thongBao = capNhatMonHoc(maMonHoc, tenMonHoc)
        flash(thongBao, "success" if thanhCong else "danger")
    except Exception as e:
        flash(f"Lỗi sửa môn học: {str(e)}", "danger")

    return redirect(url_for("main.admin"))


# ==============================
# XÓA MÔN HỌC - ADMIN
# ==============================

@main.route('/admin/mon-hoc/xoa/<maMonHoc>', methods=['POST'])
@login_required
def xoaMonHocAdmin(maMonHoc):
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='subject-list'))

    try:
        thanhCong, thongBao = xoaMonHoc(maMonHoc)
        flash(thongBao, "success" if thanhCong else "danger")
    except Exception as e:
        flash(f"Lỗi xóa môn học: {str(e)}", "danger")

    return redirect(url_for("main.admin"))


# ==============================
# THÊM NĂM HỌC - ADMIN
# ==============================

@main.route('/admin/nam-hoc/them', methods=['POST'])
@login_required
def themNamHocAdmin():
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='year-list'))

    maNamHoc = request.form.get("maNamHoc", "").strip()
    tenNamHoc = request.form.get("tenNamHoc", "").strip()
    ngayBatDau = request.form.get("ngayBatDau", "").strip()
    ngayKetThuc = request.form.get("ngayKetThuc", "").strip()

    try:
        thanhCong, thongBao = themNamHoc(
            maNamHoc,
            tenNamHoc,
            ngayBatDau,
            ngayKetThuc
        )
        flash(thongBao, "success" if thanhCong else "danger")
    except Exception as e:
        flash(f"Lỗi thêm năm học: {str(e)}", "danger")

    return redirect(url_for("main.admin"))


# ==============================
# SỬA NĂM HỌC - ADMIN
# ==============================

@main.route('/admin/nam-hoc/sua/<maNamHoc>', methods=['POST'])
@login_required
def suaNamHocAdmin(maNamHoc):
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='year-list'))

    tenNamHoc = request.form.get("tenNamHoc", "").strip()
    ngayBatDau = request.form.get("ngayBatDau", "").strip()
    ngayKetThuc = request.form.get("ngayKetThuc", "").strip()

    try:
        thanhCong, thongBao = capNhatNamHoc(
            maNamHoc,
            tenNamHoc,
            ngayBatDau,
            ngayKetThuc
        )
        flash(thongBao, "success" if thanhCong else "danger")
    except Exception as e:
        flash(f"Lỗi sửa năm học: {str(e)}", "danger")

    return redirect(url_for("main.admin"))


# ==============================
# XÓA NĂM HỌC - ADMIN
# ==============================

@main.route('/admin/nam-hoc/xoa/<maNamHoc>', methods=['POST'])
@login_required
def xoaNamHocAdmin(maNamHoc):
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='year-list'))

    try:
        thanhCong, thongBao = xoaNamHoc(maNamHoc)
        flash(thongBao, "success" if thanhCong else "danger")
    except Exception as e:
        flash(f"Lỗi xóa năm học: {str(e)}", "danger")

    return redirect(url_for("main.admin"))


# ==============================
# SỬA TÀI KHOẢN - ADMIN
# ==============================

@main.route('/admin/tai-khoan/sua/<maNguoiDung>', methods=['POST'])
@login_required
def suaTaiKhoanAdmin(maNguoiDung):
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='account-list'))

    hoTen = request.form.get("hoTen", "").strip()
    email = request.form.get("email", "").strip()
    matKhau = request.form.get("matKhau", "")

    try:
        thanhCong, thongBao = capNhatTaiKhoan(
            maNguoiDung,
            hoTen,
            email,
            matKhau
        )
        flash(thongBao, "success" if thanhCong else "danger")
    except Exception as e:
        flash(f"Lỗi sửa tài khoản: {str(e)}", "danger")

    return redirect(url_for("main.admin"))


# ==============================
# XÓA TÀI KHOẢN - ADMIN
# ==============================

@main.route('/admin/tai-khoan/xoa/<maNguoiDung>', methods=['POST'])
@login_required
def xoaTaiKhoanAdmin(maNguoiDung):
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='account-list'))

    # Không cho phép tự xóa tài khoản đang đăng nhập
    if maNguoiDung == current_user.maNguoiDung:
        flash("Bạn không thể tự xóa tài khoản đang đăng nhập.", "danger")
        return redirect(url_for("main.admin"))

    try:
        thanhCong, thongBao = xoaTaiKhoan(maNguoiDung)
        flash(thongBao, "success" if thanhCong else "danger")
    except Exception as e:
        flash(f"Lỗi xóa tài khoản: {str(e)}", "danger")

    return redirect(url_for("main.admin"))


# ==============================
# TÌM KIẾM TÀI KHOẢN - ADMIN
# ==============================

@main.route('/admin/tai-khoan/tim-kiem', methods=['GET'])
@login_required
def timKiemTaiKhoanAdmin():
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='account-list'))

    tuKhoa = request.args.get(
        "tuKhoaTaiKhoan",
        request.args.get("tuKhoa", "")
    ).strip()

    return redirect(
        url_for("main.admin", tuKhoaTaiKhoan=tuKhoa)
    )
@main.route("/admin/tai-khoan/giao-vien/them", methods=["POST"])
@login_required

# Tạo tài khoản giáo viên từ trang quản trị
def themTaiKhoanGiaoVienAdmin():
    # Kiểm tra quyền quản trị viên
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện chức năng này.", "danger")
        return redirect(url_for("main.login", page="account-teacher"))

    # Lấy thông tin từ form
    hoTen = request.form.get("hoTen", "").strip()
    email = request.form.get("email", "").strip()
    matKhau = request.form.get("matKhau", "").strip()

    # Kiểm tra dữ liệu nhập
    if not hoTen or not email or not matKhau:
        flash("Vui lòng nhập đầy đủ thông tin.", "danger")
        return redirect(url_for("main.admin", page="account-teacher"))

    try:
        # Gọi DAO tạo tài khoản giáo viên
        # Không truyền monGiangDay vì DAO không nhận tham số này
        thanhCong, thongBao = taoTaiKhoanGiaoVien(
            hoTen=hoTen,
            email=email,
            matKhau=matKhau
        )

        # Hiển thị kết quả thực tế từ DAO
        if thanhCong:
            flash(thongBao, "success")
        else:
            flash(thongBao, "danger")

    except Exception as e:
        flash(f"Không thể tạo tài khoản giáo viên: {str(e)}", "danger")

    return redirect(url_for("main.admin", page="account-teacher"))

@main.route("/admin/tai-khoan/giao-vu/them", methods=["POST"])
@login_required
def themTaiKhoanGiaoVuAdmin():
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện chức năng này.", "danger")
        return redirect(url_for("main.login"))

    hoTen = request.form.get("hoTen", "").strip()
    email = request.form.get("email", "").strip()
    matKhau = request.form.get("matKhau", "").strip()

    if not hoTen or not email or not matKhau:
        flash("Vui lòng nhập đầy đủ thông tin.", "danger")
        return redirect(url_for("main.admin", page="account-staff"))

    try:
        taoTaiKhoanGiaoVu(
            hoTen=hoTen,
            email=email,
            matKhau=matKhau
        )
        flash("Tạo tài khoản giáo vụ thành công.", "success")
    except Exception as e:
        flash(f"Không thể tạo tài khoản giáo vụ: {str(e)}", "danger")

    return redirect(url_for("main.admin", page="account-staff"))
# ==============================
# CẬP NHẬT QUY ĐỊNH - ADMIN
# ==============================

@main.route('/admin/quy-dinh/cap-nhat', methods=['POST'])
@login_required
def capNhatQuyDinhAdmin():
    if not getattr(current_user, "quanTriVien", None):
        flash("Bạn không có quyền thực hiện thao tác này.", "danger")
        return redirect(url_for("main.login", page='rule-min'))

    quyDinhCu = layQuyDinh()

    tuoiToiThieu = request.form.get("tuoiToiThieu")
    tuoiToiDa = request.form.get("tuoiToiDa")
    siSoToiDa = request.form.get("siSoToiDa")

    diemQuaMon = request.form.get(
        "diemQuaMon",
        quyDinhCu["diemQuaMon"]
    )

    soLopToiThieuMoiKhoi = request.form.get(
        "soLopToiThieuMoiKhoi",
        quyDinhCu["soLopToiThieuMoiKhoi"]
    )

    maQuanTri = current_user.quanTriVien.maQuanTri

    try:
        thanhCong, thongBao = capNhatQuyDinh(
            tuoiToiThieu,
            tuoiToiDa,
            siSoToiDa,
            diemQuaMon,
            soLopToiThieuMoiKhoi,
            maQuanTri
        )

        flash(thongBao, "success" if thanhCong else "danger")

    except Exception as e:
        flash(f"Lỗi cập nhật quy định: {str(e)}", "danger")

    return redirect(url_for("main.admin"))


@main.route('/about')
def about():
    return render_template('about.html')


@main.route('/contact')
def contact():
    return render_template('contact.html')