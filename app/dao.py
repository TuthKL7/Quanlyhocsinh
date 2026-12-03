import json
import uuid

from datetime import date

from app import db
from app.models import (
    HocSinh, LopHoc, GiaoVien, GiaoVu,
    QuanTriVien, MonHoc, QuyDinh, NamHoc,
    PhanCongGiangDay, NguoiDung, Diem,
    BaoCaoTongKetMonHoc
)

from sqlalchemy import func

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)

#ĐĂNG NHẬP
def xacThucDangNhap(email: str, matKhau: str):
  if not email or not matKhau:
    return None, "Vui lòng nhập đầy đủ email và mật khẩu."

  user = NguoiDung.query.filter_by(email=email.strip()).first()
  if not user:
    return None, "Email hoặc mật khẩu không chính xác."

  matKhauHopLe = check_password_hash(user.matKhau, matKhau) or (user.matKhau == matKhau)
  if not matKhauHopLe:
    return None, "Email hoặc mật khẩu không chính xác."

  return user, "Đăng nhập thành công."


def layRouteTheoVaiTro(user: NguoiDung):
  if getattr(user, "giaoVu", None):
    return "main.staff"
  if getattr(user, "giaoVien", None):
    return "main.teacher"
  if getattr(user, "quanTriVien", None):
    return "main.admin"
  return "main.login"


#LẤY TỔNG QUAN
def layTongQuanAdmin():
  return{
    "tongHocSinh": HocSinh.query.count(),
    "tongGiaoVien": GiaoVien.query.count(),
    "tongGiaoVu": GiaoVu.query.count(),
    "tongMonHoc": MonHoc.query.count(),
    "tongNguoiDung":NguoiDung.query.count()
  }

def layTongQuanGiaoVien(maGiaoVien: str):
  if not maGiaoVien:
    return {
        "lopPhuTrach": 0,
        "monGiangDay": 0,
        "tongHocSinh": 0,
    }

  lopRows = (
      PhanCongGiangDay.query.with_entities(PhanCongGiangDay.maLopHoc)
      .filter(
          PhanCongGiangDay.maGiaoVien == maGiaoVien,
          PhanCongGiangDay.maLopHoc.isnot(None),
      ).distinct().all()
  )
  dsMaLop = [row.maLopHoc for row in lopRows]

  soMon = (
      PhanCongGiangDay.query.with_entities(PhanCongGiangDay.maMonHoc)
      .filter(
          PhanCongGiangDay.maGiaoVien == maGiaoVien,
          PhanCongGiangDay.maMonHoc.isnot(None),
      ).distinct().count()
  )

  if dsMaLop:
    soHocSinh = (
        HocSinh.query.with_entities(HocSinh.maHocSinh).filter(HocSinh.maLopHoc.in_(dsMaLop)).distinct().count())
  else:
    soHocSinh = 0

  return {
      "lopPhuTrach": len(dsMaLop),
      "monGiangDay": soMon,
      "tongHocSinh": soHocSinh,
  }


def layTongQuanGiaoVu():
  return{
    "tongHocSinh": HocSinh.query.count(),
    "tongLopHoc": LopHoc.query.count(),
    "tongPhanCongGiangDay": PhanCongGiangDay.query.count()
  }



def layQuyDinh():
    qd = QuyDinh.query.order_by(
        QuyDinh.maQuyDinh.desc()
    ).first()

    if qd:
        return {
            "tuoiToiThieu": qd.tuoiToiThieu,
            "tuoiToiDa": qd.tuoiToiDa,
            "siSoToiDa": qd.siSoToiDa,
            "diemQuaMon": qd.diemQuaMon,
            "soLopToiThieuMoiKhoi": qd.soLopToiThieuMoiKhoi
        }

    return {
        "tuoiToiThieu": 15,
        "tuoiToiDa": 20,
        "siSoToiDa": 40,
        "diemQuaMon": 5.0,
        "soLopToiThieuMoiKhoi": 1
    }

# ==============================
# CẬP NHẬT QUY ĐỊNH
# ==============================

def capNhatQuyDinh(
    tuoiToiThieu,
    tuoiToiDa,
    siSoToiDa,
    diemQuaMon,
    soLopToiThieuMoiKhoi,
    maQuanTri=None
):
    try:
        tuoiToiThieu = int(tuoiToiThieu)
        tuoiToiDa = int(tuoiToiDa)
        siSoToiDa = int(siSoToiDa)
        diemQuaMon = float(diemQuaMon)
        soLopToiThieuMoiKhoi = int(soLopToiThieuMoiKhoi)

        if tuoiToiThieu < 0 or tuoiToiDa < tuoiToiThieu:
            return False, "Khoảng tuổi không hợp lệ."

        if siSoToiDa <= 0 or soLopToiThieuMoiKhoi <= 0:
            return False, "Sĩ số và số lớp tối thiểu phải lớn hơn 0."

        if not 0 <= diemQuaMon <= 10:
            return False, "Điểm qua môn phải nằm trong khoảng 0 đến 10."

        quyDinh = QuyDinh.query.order_by(
            QuyDinh.maQuyDinh.desc()
        ).first()

        if not quyDinh:
            maQuyDinh = f"QD{uuid.uuid4().hex[:6].upper()}"

            quyDinh = QuyDinh(
                maQuyDinh=maQuyDinh,
                maQuanTri=maQuanTri,
                tuoiToiThieu=tuoiToiThieu,
                tuoiToiDa=tuoiToiDa,
                siSoToiDa=siSoToiDa,
                diemQuaMon=diemQuaMon,
                soLopToiThieuMoiKhoi=soLopToiThieuMoiKhoi
            )

            db.session.add(quyDinh)
        else:
            quyDinh.tuoiToiThieu = tuoiToiThieu
            quyDinh.tuoiToiDa = tuoiToiDa
            quyDinh.siSoToiDa = siSoToiDa
            quyDinh.diemQuaMon = diemQuaMon
            quyDinh.soLopToiThieuMoiKhoi = soLopToiThieuMoiKhoi

            if maQuanTri:
                quyDinh.maQuanTri = maQuanTri

        db.session.commit()
        return True, "Cập nhật quy định thành công."

    except (TypeError, ValueError):
        db.session.rollback()
        return False, "Dữ liệu quy định không hợp lệ."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi cập nhật quy định: {str(e)}"

def tinhTuoi(ngaySinh: date, moc: date):
    return moc.year -ngaySinh.year- ((ngaySinh.month, ngaySinh.day)>(moc.month,moc.day))

def kiemTraTuoi(ngaySinh: date, quyDinh: dict):
  tuoi = tinhTuoi(ngaySinh,date.today())

  if tuoi < quyDinh["tuoiToiThieu"] or tuoi > quyDinh["tuoiToiDa"]:
    return (
        False,
        (
            f"Tuổi học sinh hiện tại là {tuoi}, không nằm trong quy định từ"
            f" {quyDinh['tuoiToiThieu']} đến {quyDinh['tuoiToiDa']} tuổi."
        ),
    )
  return True, "Tuổi hợp lệ."


def kiemTraThongTinHocSinh(formData: dict, quyDinh: dict):
  """
    Trả về: (hopLe: bool, thongBao: str, duLieuChuan: dict | None)
    """

  hoTen = (formData.get("hoTen") or "").strip()
  gioiTinhRaw = formData.get("gioiTinh")
  ngaySinhStr = (formData.get("ngaySinh") or "").strip()
  diaChi = (formData.get("diaChi") or "").strip() or None
  soDienThoai = (formData.get("soDienThoai") or "").strip() or None
  email = (formData.get("email") or "").strip() or None
  maLopHoc = (formData.get("maLopHoc") or "").strip() or None

  if not hoTen or not ngaySinhStr:
    return False, "Vui lòng nhập đầy đủ Họ tên và Ngày sinh.", None

  try:
    ngaySinh = date.fromisoformat(ngaySinhStr)
  except ValueError:
    return False, "Ngày sinh không hợp lệ.", None

  tuoiOk, tuoiMsg = kiemTraTuoi(ngaySinh, quyDinh)
  if not tuoiOk:
    return False, tuoiMsg, None

  gioiTinh = int(gioiTinhRaw) if gioiTinhRaw in ("0", "1") else None

  return (
      True,
      "Thông tin học sinh hợp lệ.",
      {
          "hoTen": hoTen,
          "gioiTinh": gioiTinh,
          "ngaySinh": ngaySinh,
          "diaChi": diaChi,
          "soDienThoai": soDienThoai,
          "email": email,
          "maLopHoc": maLopHoc,
      },
  )


def sinhMaHocSinh():
  soLuong = db.session.query(func.count(HocSinh.maHocSinh)).scalar() or 0
  maHS = f"HS{soLuong + 1:04d}"
  while HocSinh.query.filter_by(maHocSinh=maHS).first():
    maHS = f"HS{uuid.uuid4().hex[:6].upper()}"
  return maHS


def layDanhSachLop():
  return LopHoc.query.order_by(LopHoc.khoi.asc(), LopHoc.tenLop.asc()).all()

# ==============================
# QUẢN LÝ MÔN HỌC
# ==============================

# Lấy danh sách môn học
def layDanhSachMonHoc():
    return MonHoc.query.order_by(
        MonHoc.tenMonHoc.asc()
    ).all()


# Tìm kiếm môn học theo mã hoặc tên
def timKiemMonHoc(tuKhoa):
    tuKhoa = (tuKhoa or "").strip()

    return MonHoc.query.filter(
        db.or_(
            MonHoc.maMonHoc.ilike(f"%{tuKhoa}%"),
            MonHoc.tenMonHoc.ilike(f"%{tuKhoa}%")
        )
    ).order_by(MonHoc.tenMonHoc.asc()).all()


# Thêm môn học
def themMonHoc(maMonHoc, tenMonHoc):
    maMonHoc = (maMonHoc or "").strip()
    tenMonHoc = (tenMonHoc or "").strip()

    if not maMonHoc or not tenMonHoc:
        return False, "Vui lòng nhập đầy đủ mã và tên môn học."

    if MonHoc.query.filter_by(maMonHoc=maMonHoc).first():
        return False, "Mã môn học đã tồn tại."

    try:
        monHoc = MonHoc(
            maMonHoc=maMonHoc,
            tenMonHoc=tenMonHoc
        )

        db.session.add(monHoc)
        db.session.commit()

        return True, "Thêm môn học thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi thêm môn học: {str(e)}"


# Cập nhật môn học
def capNhatMonHoc(maMonHoc, tenMonHoc):
    maMonHoc = (maMonHoc or "").strip()
    tenMonHoc = (tenMonHoc or "").strip()

    if not maMonHoc or not tenMonHoc:
        return False, "Vui lòng nhập đầy đủ thông tin."

    monHoc = MonHoc.query.filter_by(
        maMonHoc=maMonHoc
    ).first()

    if not monHoc:
        return False, "Không tìm thấy môn học."

    try:
        monHoc.tenMonHoc = tenMonHoc
        db.session.commit()

        return True, "Cập nhật môn học thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi cập nhật môn học: {str(e)}"


# Xóa môn học
def xoaMonHoc(maMonHoc):
    monHoc = MonHoc.query.filter_by(
        maMonHoc=maMonHoc
    ).first()

    if not monHoc:
        return False, "Không tìm thấy môn học."

    # Không xóa nếu môn học đang được phân công giảng dạy
    if monHoc.phanCongs:
        return False, "Không thể xóa môn học đang được phân công giảng dạy."

    try:
        db.session.delete(monHoc)
        db.session.commit()

        return True, "Xóa môn học thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi xóa môn học: {str(e)}"

# ==============================
# QUẢN LÝ NĂM HỌC
# ==============================

# Lấy danh sách năm học
def layDanhSachNamHoc():
    return NamHoc.query.order_by(
        NamHoc.ngayBatDau.desc()
    ).all()


# Lấy năm học hiện tại
def layNamHocHienTai():
    homNay = date.today()

    return NamHoc.query.filter(
        NamHoc.ngayBatDau <= homNay,
        NamHoc.ngayKetThuc >= homNay
    ).first()


# Lấy năm học theo mã
def layNamHocTheoMa(maNamHoc):
    if not maNamHoc:
        return None

    return NamHoc.query.filter_by(
        maNamHoc=maNamHoc
    ).first()


# Tìm kiếm năm học
def timKiemNamHoc(tuKhoa):
    tuKhoa = (tuKhoa or "").strip()

    return NamHoc.query.filter(
        db.or_(
            NamHoc.maNamHoc.ilike(f"%{tuKhoa}%"),
            NamHoc.tenNamHoc.ilike(f"%{tuKhoa}%")
        )
    ).order_by(NamHoc.ngayBatDau.desc()).all()


# Thêm năm học
def themNamHoc(maNamHoc, tenNamHoc, ngayBatDau, ngayKetThuc):
    maNamHoc = (maNamHoc or "").strip()
    tenNamHoc = (tenNamHoc or "").strip()

    if not maNamHoc or not tenNamHoc or not ngayBatDau or not ngayKetThuc:
        return False, "Vui lòng nhập đầy đủ thông tin năm học."

    if isinstance(ngayBatDau, str):
        ngayBatDau = date.fromisoformat(ngayBatDau)

    if isinstance(ngayKetThuc, str):
        ngayKetThuc = date.fromisoformat(ngayKetThuc)

    if ngayBatDau >= ngayKetThuc:
        return False, "Ngày bắt đầu phải trước ngày kết thúc."

    if layNamHocTheoMa(maNamHoc):
        return False, "Mã năm học đã tồn tại."

    try:
        namHoc = NamHoc(
            maNamHoc=maNamHoc,
            tenNamHoc=tenNamHoc,
            ngayBatDau=ngayBatDau,
            ngayKetThuc=ngayKetThuc
        )

        db.session.add(namHoc)
        db.session.commit()

        return True, "Thêm năm học thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi thêm năm học: {str(e)}"


# Cập nhật năm học
def capNhatNamHoc(maNamHoc, tenNamHoc, ngayBatDau, ngayKetThuc):
    namHoc = layNamHocTheoMa(maNamHoc)

    if not namHoc:
        return False, "Không tìm thấy năm học."

    try:
        if isinstance(ngayBatDau, str):
            ngayBatDau = date.fromisoformat(ngayBatDau)

        if isinstance(ngayKetThuc, str):
            ngayKetThuc = date.fromisoformat(ngayKetThuc)

        if not tenNamHoc or not ngayBatDau or not ngayKetThuc:
            return False, "Vui lòng nhập đầy đủ thông tin."

        if ngayBatDau >= ngayKetThuc:
            return False, "Ngày bắt đầu phải trước ngày kết thúc."

        namHoc.tenNamHoc = tenNamHoc.strip()
        namHoc.ngayBatDau = ngayBatDau
        namHoc.ngayKetThuc = ngayKetThuc

        db.session.commit()

        return True, "Cập nhật năm học thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi cập nhật năm học: {str(e)}"


# Xóa năm học
def xoaNamHoc(maNamHoc):
    namHoc = layNamHocTheoMa(maNamHoc)

    if not namHoc:
        return False, "Không tìm thấy năm học."

    try:
        if namHoc.lopHocs:
            return False, "Không thể xóa năm học đang có lớp học."

        db.session.delete(namHoc)
        db.session.commit()

        return True, "Xóa năm học thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi xóa năm học: {str(e)}"


# ==============================
# QUẢN LÝ TÀI KHOẢN
# ==============================

# Lấy danh sách tài khoản
def layDanhSachTaiKhoan():
    return NguoiDung.query.order_by(
        NguoiDung.hoTen.asc()
    ).all()


# Tìm kiếm tài khoản theo mã, họ tên hoặc email
def timKiemTaiKhoan(tuKhoa):
    tuKhoa = (tuKhoa or "").strip()

    return NguoiDung.query.filter(
        db.or_(
            NguoiDung.maNguoiDung.ilike(f"%{tuKhoa}%"),
            NguoiDung.hoTen.ilike(f"%{tuKhoa}%"),
            NguoiDung.email.ilike(f"%{tuKhoa}%")
        )
    ).order_by(NguoiDung.hoTen.asc()).all()


# Tạo mã người dùng
def sinhMaNguoiDung():
    soLuong = NguoiDung.query.count()
    ma = f"ND{soLuong + 1:04d}"

    while NguoiDung.query.filter_by(maNguoiDung=ma).first():
        ma = f"ND{uuid.uuid4().hex[:6].upper()}"

    return ma


# Tạo tài khoản giáo viên
def taoTaiKhoanGiaoVien(hoTen, email, matKhau):
    hoTen = (hoTen or "").strip()
    email = (email or "").strip()
    matKhau = matKhau or ""

    if not hoTen or not email or not matKhau:
        return False, "Vui lòng nhập đầy đủ thông tin."

    if NguoiDung.query.filter_by(email=email).first():
        return False, "Email đã được sử dụng."

    maNguoiDung = sinhMaNguoiDung()

    try:
        nguoiDung = NguoiDung(
            maNguoiDung=maNguoiDung,
            hoTen=hoTen,
            chucVu="Giáo viên",
            email=email,
            matKhau=generate_password_hash(matKhau)
        )

        giaoVien = GiaoVien(
            maGiaoVien=f"GV{maNguoiDung[2:]}",
            maNguoiDung=maNguoiDung
        )

        db.session.add(nguoiDung)
        db.session.add(giaoVien)
        db.session.commit()

        return True, "Tạo tài khoản giáo viên thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi tạo tài khoản giáo viên: {str(e)}"


# Tạo tài khoản giáo vụ
def taoTaiKhoanGiaoVu(hoTen, email, matKhau):
    hoTen = (hoTen or "").strip()
    email = (email or "").strip()
    matKhau = matKhau or ""

    if not hoTen or not email or not matKhau:
        return False, "Vui lòng nhập đầy đủ thông tin."

    if NguoiDung.query.filter_by(email=email).first():
        return False, "Email đã được sử dụng."

    maNguoiDung = sinhMaNguoiDung()

    try:
        nguoiDung = NguoiDung(
            maNguoiDung=maNguoiDung,
            hoTen=hoTen,
            chucVu="Giáo vụ",
            email=email,
            matKhau=generate_password_hash(matKhau)
        )

        giaoVu = GiaoVu(
            maGiaoVu=f"GU{maNguoiDung[2:]}",
            maNguoiDung=maNguoiDung
        )

        db.session.add(nguoiDung)
        db.session.add(giaoVu)
        db.session.commit()

        return True, "Tạo tài khoản giáo vụ thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi tạo tài khoản giáo vụ: {str(e)}"


# Cập nhật tài khoản
def capNhatTaiKhoan(maNguoiDung, hoTen, email, matKhau=None):
    nguoiDung = NguoiDung.query.filter_by(
        maNguoiDung=maNguoiDung
    ).first()

    if not nguoiDung:
        return False, "Không tìm thấy tài khoản."

    hoTen = (hoTen or "").strip()
    email = (email or "").strip()

    if not hoTen or not email:
        return False, "Họ tên và email không được để trống."

    emailTonTai = NguoiDung.query.filter(
        NguoiDung.email == email,
        NguoiDung.maNguoiDung != maNguoiDung
    ).first()

    if emailTonTai:
        return False, "Email đã được tài khoản khác sử dụng."

    try:
        nguoiDung.hoTen = hoTen
        nguoiDung.email = email

        if matKhau and matKhau.strip():
            nguoiDung.matKhau = generate_password_hash(
                matKhau.strip()
            )

        db.session.commit()
        return True, "Cập nhật tài khoản thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi cập nhật tài khoản: {str(e)}"


# Xóa tài khoản
def xoaTaiKhoan(maNguoiDung):
    nguoiDung = NguoiDung.query.filter_by(
        maNguoiDung=maNguoiDung
    ).first()

    if not nguoiDung:
        return False, "Không tìm thấy tài khoản."

    try:
        # Không xóa giáo viên đang có phân công
        if nguoiDung.giaoVien and nguoiDung.giaoVien.phanCongs:
            return False, "Không thể xóa giáo viên đang có phân công giảng dạy."

        db.session.delete(nguoiDung)
        db.session.commit()

        return True, "Xóa tài khoản thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi xóa tài khoản: {str(e)}"


def themHocSinh(formData: dict, maGiaoVu: str = None):
  """
    Trả về: (thanhCong: bool, thongBao: str, hocSinh: HocSinh | None)
    """
  qd = layQuyDinh()
  hopLe, thongBao, data = kiemTraThongTinHocSinh(formData, qd)
  if not hopLe:
    return False, thongBao, None

  lopObj = None
  if data["maLopHoc"]:
    lopObj = LopHoc.query.filter_by(maLopHoc=data["maLopHoc"]).first()
    if not lopObj:
      return False, "Lớp được chọn không tồn tại.", None

    siSoHienTai = HocSinh.query.filter_by(maLopHoc=lopObj.maLopHoc).count()
    siSoToiDa = (
        lopObj.siSoLop
        if (lopObj.siSoLop and lopObj.siSoLop > 0)
        else qd["siSoToiDa"]
    )
    if siSoHienTai >= siSoToiDa:
      return (
          False,
          f"Lớp {lopObj.tenLop} đã đủ sĩ số tối đa ({siSoToiDa} học sinh).",
          None,
      )

  try:
    hocSinh = HocSinh(
        maHocSinh=sinhMaHocSinh(),
        maGiaoVu=maGiaoVu,
        maLopHoc=lopObj.maLopHoc if lopObj else None,
        hoTen=data["hoTen"],
        ngaySinh=data["ngaySinh"],
        gioiTinh=data["gioiTinh"],
        diaChi=data["diaChi"],
        soDienThoai=data["soDienThoai"],
        email=data["email"],
    )
    db.session.add(hocSinh)

    if lopObj:
      lopObj.siSoLop = HocSinh.query.filter_by(maLopHoc=lopObj.maLopHoc).count() + 1

    db.session.commit()
    return (
        True,
        f"Lưu hồ sơ thành công cho học sinh {hocSinh.hoTen} ({hocSinh.maHocSinh})!",
        hocSinh,
    )
  except Exception as e:
    db.session.rollback()
    return False, f"Lỗi khi lưu hồ sơ học sinh: {str(e)}", None

"""LẬP DANH SÁCH LỚP
"""
def layDanhSachLop():
  return LopHoc.query.order_by(LopHoc.khoi.asc(), LopHoc.tenLop.asc()).all()


def layLopTheoMa(maLopHoc: str):
  if not maLopHoc:
    return None
  return LopHoc.query.filter_by(maLopHoc=maLopHoc).first()


def layHocSinhTheoLop(maLopHoc: str):
  if not maLopHoc:
    return []
  return (
      HocSinh.query.filter_by(maLopHoc=maLopHoc)
      .order_by(HocSinh.hoTen.asc(), HocSinh.maHocSinh.asc())
      .all()
  )


def layHocSinhChuaCoLop():
  return (
      HocSinh.query.filter(HocSinh.maLopHoc.is_(None))
      .order_by(HocSinh.hoTen.asc(), HocSinh.maHocSinh.asc())
      .all()
  )


def kiemTraSiSoLop(lopObj, soHocSinhThemMoi, quyDinh):
    if not lopObj:
        return False, "Không tìm thấy lớp học."

    siSoHienTai = HocSinh.query.filter_by(
        maLopHoc=lopObj.maLopHoc
    ).count()

    siSoToiDa = quyDinh["siSoToiDa"]

    if siSoHienTai + soHocSinhThemMoi > siSoToiDa:
        return (
            False,
            f"Lớp {lopObj.tenLop} chỉ được tối đa "
            f"{siSoToiDa} học sinh."
        )

    return True, "Sĩ số hợp lệ."


def capNhatSiSoLop(maLopHoc):
    lopObj = layLopTheoMa(maLopHoc)

    if lopObj:
        lopObj.siSoLop = HocSinh.query.filter_by(
            maLopHoc=maLopHoc
        ).count()


def themHocSinhVaoLop(maLopHoc: str, danhSachMaHocSinh: list[str]):
  lopObj = layLopTheoMa(maLopHoc)
  if not lopObj:
    return False, "Vui lòng chọn lớp học hợp lệ."

  maDaCo = {hs.maHocSinh for hs in layHocSinhTheoLop(maLopHoc)}
  maCanThem = [
      ma.strip()
      for ma in set(danhSachMaHocSinh or [])
      if ma and ma.strip() and ma.strip() not in maDaCo
  ]

  if not maCanThem:
    return False, "Vui lòng chọn ít nhất một học sinh chưa có lớp."

  quyDinh = layQuyDinh()
  okSiSo, msgSiSo = kiemTraSiSoLop(lopObj, len(maCanThem), quyDinh)
  if not okSiSo:
    return False, msgSiSo

  try:
    for maHs in maCanThem:
      hs = HocSinh.query.filter_by(maHocSinh=maHs).first()
      if not hs:
        db.session.rollback()
        return False, f"Không tìm thấy học sinh {maHs}."
      hs.maLopHoc = maLopHoc

    capNhatSiSoLop(maLopHoc)
    db.session.commit()
    return True, f"Đã thêm {len(maCanThem)} học sinh vào lớp {lopObj.tenLop}."
  except Exception as e:
    db.session.rollback()
    return False, f"Lỗi khi lập danh sách lớp: {str(e)}"


def dieuChinhLopHocSinh(maHocSinh: str, maLopMoi: str | None):
  hs = HocSinh.query.filter_by(maHocSinh=maHocSinh).first()
  if not hs:
    return False, "Không tìm thấy học sinh."

  maLopCu = hs.maLopHoc
  if maLopMoi:
    lopMoi = layLopTheoMa(maLopMoi)
    if not lopMoi:
      return False, "Lớp chuyển đến không tồn tại."
    if maLopCu != maLopMoi:
      quyDinh = layQuyDinh()
      okSiSo, msgSiSo = kiemTraSiSoLop(lopMoi, 1, quyDinh)
      if not okSiSo:
        return False, msgSiSo

  try:
    hs.maLopHoc = maLopMoi if maLopMoi else None
    if maLopCu:
      capNhatSiSoLop(maLopCu)
    if maLopMoi:
      capNhatSiSoLop(maLopMoi)
    db.session.commit()
    return True, "Đã cập nhật lớp cho học sinh."
  except Exception as e:
    db.session.rollback()
    return False, f"Lỗi khi điều chỉnh lớp: {str(e)}"



# ==============================
# LẤY PHÂN CÔNG GIẢNG DẠY CỦA GIÁO VIÊN
# ==============================


def layPhanCongGiaoVien(maGiaoVien):

    return (
        PhanCongGiangDay.query
        .filter_by(maGiaoVien=maGiaoVien)
        .order_by(
            PhanCongGiangDay.namHoc.asc(),
            PhanCongGiangDay.hocKy.asc(),
            PhanCongGiangDay.maLopHoc.asc(),
            PhanCongGiangDay.maMonHoc.asc()
        )
        .all()
    )


# ==============================
# LẤY DANH SÁCH HỌC SINH VÀ ĐIỂM ĐÃ NHẬP
# ==============================


def layHocSinhNhapDiem(maPhanCong):

    # 1. Kiểm tra phân công giảng dạy
    phanCong = PhanCongGiangDay.query.filter_by(
        maPhanCong=maPhanCong
    ).first()

    if not phanCong:
        return []

    # 2. Lấy danh sách học sinh thuộc lớp
    dsHocSinh = (
        HocSinh.query
        .filter_by(maLopHoc=phanCong.maLopHoc)
        .order_by(HocSinh.hoTen.asc())
        .all()
    )

    # 3. Lấy toàn bộ điểm của phân công
    dsDiem = (
        Diem.query
        .filter_by(maPhanCong=maPhanCong)
        .order_by(Diem.ngayNhap.asc(), Diem.maDiem.asc())
        .all()
    )

    # 4. Gom điểm theo mã học sinh
    diemTheoHocSinh = {}

    for diem in dsDiem:

        maHocSinh = diem.maHocSinh

        if maHocSinh not in diemTheoHocSinh:
            diemTheoHocSinh[maHocSinh] = {
                "diem15P": [],
                "diem1T": [],
                "diemThi": []
            }

        if diem.loaiDiem == "15P":
            diemTheoHocSinh[maHocSinh]["diem15P"].append(
                diem.giaTri
            )

        elif diem.loaiDiem == "1T":
            diemTheoHocSinh[maHocSinh]["diem1T"].append(
                diem.giaTri
            )

        elif diem.loaiDiem == "THI":
            diemTheoHocSinh[maHocSinh]["diemThi"].append(
                diem.giaTri
            )

    # 5. Tạo danh sách kết quả trả về
    ketQua = []

    for hs in dsHocSinh:

        diemHS = diemTheoHocSinh.get(
            hs.maHocSinh,
            {
                "diem15P": [],
                "diem1T": [],
                "diemThi": []
            }
        )

        ketQua.append({
            "maHocSinh": hs.maHocSinh,
            "hoTen": hs.hoTen,
            "diem15P": diemHS["diem15P"],
            "diem1T": diemHS["diem1T"],
            "diemThi": diemHS["diemThi"]
        })

    return ketQua


# ==============================
# LƯU TOÀN BỘ ĐIỂM HỌC SINH
# ==============================


def luuDiemHocSinh(maPhanCong, dsDiem):
    try:
        # 1. Kiểm tra phân công giảng dạy
        phanCong = PhanCongGiangDay.query.filter_by(
            maPhanCong=maPhanCong
        ).first()

        if not phanCong:
            return False, "Không tìm thấy phân công giảng dạy."

        # 2. Kiểm tra danh sách điểm gửi lên
        if not isinstance(dsDiem, list) or not dsDiem:
            return False, "Danh sách điểm không hợp lệ."

        # 3. Lấy học sinh thuộc lớp được phân công
        dsHocSinh = HocSinh.query.filter_by(
            maLopHoc=phanCong.maLopHoc
        ).all()

        if not dsHocSinh:
            return False, "Lớp học chưa có học sinh."

        dsMaHocSinh = {
            hs.maHocSinh for hs in dsHocSinh
        }

        dsDiemMoi = []
        dsMaDaXuLy = set()

        # 4. Kiểm tra toàn bộ dữ liệu trước khi xóa điểm cũ
        for item in dsDiem:

            if not isinstance(item, dict):
                return False, "Dữ liệu học sinh không hợp lệ."

            maHocSinh = item.get("maHocSinh")

            if maHocSinh not in dsMaHocSinh:
                return False, (
                    f"Học sinh {maHocSinh} không thuộc lớp được phân công."
                )

            if maHocSinh in dsMaDaXuLy:
                return False, (
                    f"Học sinh {maHocSinh} bị gửi dữ liệu trùng."
                )

            dsMaDaXuLy.add(maHocSinh)

            diem15P = item.get("15P", [])
            diem1T = item.get("1T", [])
            diemThi = item.get("THI", [])

            if not isinstance(diem15P, list):
                return False, "Danh sách điểm 15 phút không hợp lệ."

            if not isinstance(diem1T, list):
                return False, "Danh sách điểm một tiết không hợp lệ."

            if not isinstance(diemThi, list):
                return False, "Danh sách điểm thi không hợp lệ."

            # Bỏ các ô điểm chưa nhập
            diem15P = [
                x for x in diem15P
                if x is not None and str(x).strip() != ""
            ]

            diem1T = [
                x for x in diem1T
                if x is not None and str(x).strip() != ""
            ]

            diemThi = [
                x for x in diemThi
                if x is not None and str(x).strip() != ""
            ]

            # 5. Kiểm tra số lượng cột điểm
            if not 1 <= len(diem15P) <= 5:
                return False, (
                    f"Học sinh {maHocSinh} phải có từ 1 đến 5 điểm 15 phút."
                )

            if not 1 <= len(diem1T) <= 3:
                return False, (
                    f"Học sinh {maHocSinh} phải có từ 1 đến 3 điểm một tiết."
                )

            if len(diemThi) != 1:
                return False, (
                    f"Học sinh {maHocSinh} phải có đúng 1 điểm thi."
                )

            # 6. Kiểm tra và tạo dữ liệu điểm
            cacLoaiDiem = [
                ("15P", diem15P, 1),
                ("1T", diem1T, 2),
                ("THI", diemThi, 3)
            ]

            for loaiDiem, danhSach, heSo in cacLoaiDiem:

                for giaTri in danhSach:

                    try:
                        giaTri = float(giaTri)
                    except (TypeError, ValueError):
                        return False, "Dữ liệu điểm không hợp lệ."

                    if not 0 <= giaTri <= 10:
                        return False, "Điểm phải nằm trong khoảng 0 đến 10."

                    dsDiemMoi.append(
                        Diem(
                            maDiem=f"DIEM{uuid.uuid4().hex[:8].upper()}",
                            maHocSinh=maHocSinh,
                            maPhanCong=maPhanCong,
                            loaiDiem=loaiDiem,
                            giaTri=giaTri,
                            heSo=heSo,
                            ngayNhap=date.today()
                        )
                    )

        # 7. Kiểm tra đã gửi đủ học sinh trong lớp
        if dsMaDaXuLy != dsMaHocSinh:
            return False, "Danh sách học sinh gửi lên chưa đầy đủ."

        # 8. Xóa điểm cũ của phân công hiện tại
        Diem.query.filter_by(
            maPhanCong=maPhanCong
        ).delete(synchronize_session=False)

        # 9. Lưu điểm mới
        db.session.add_all(dsDiemMoi)

        db.session.commit()

        return True, "Lưu điểm toàn bộ học sinh thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi lưu điểm: {str(e)}"



# ==============================
# BÁO CÁO ĐIỂM TRUNG BÌNH LỚP
# ==============================

def layBaoCaoDiemTrungBinhLop(
    maLopHoc,
    maMonHoc=None,
    hocKy=None,
    namHoc=None
):

    try:
        # Lấy toàn bộ học sinh trong lớp
        dsHocSinh = (
            HocSinh.query
            .filter_by(maLopHoc=maLopHoc)
            .order_by(HocSinh.hoTen.asc())
            .all()
        )

        # Lấy các phân công phù hợp với lớp, môn, học kỳ, năm học
        queryPhanCong = PhanCongGiangDay.query.filter_by(
            maLopHoc=maLopHoc
        )

        if maMonHoc:
            queryPhanCong = queryPhanCong.filter_by(
                maMonHoc=maMonHoc
            )

        if hocKy:
            queryPhanCong = queryPhanCong.filter_by(
                hocKy=int(hocKy)
            )

        if namHoc:
            queryPhanCong = queryPhanCong.filter_by(
                namHoc=namHoc
            )

        dsPhanCong = queryPhanCong.all()

        ketQua = []

        for hs in dsHocSinh:

            dsDiemTrungBinhMon = []

            # Tính điểm trung bình từng phân công (môn học)
            for pc in dsPhanCong:

                dsDiem = Diem.query.filter_by(
                    maHocSinh=hs.maHocSinh,
                    maPhanCong=pc.maPhanCong
                ).all()

                if not dsDiem:
                    continue

                tongDiem = sum(
                    diem.giaTri * diem.heSo
                    for diem in dsDiem
                )

                tongHeSo = sum(
                    diem.heSo
                    for diem in dsDiem
                )

                if tongHeSo > 0:
                    diemTrungBinhMon = tongDiem / tongHeSo
                    dsDiemTrungBinhMon.append(
                        diemTrungBinhMon
                    )

            # Điểm trung bình học kỳ là trung bình
            # các điểm trung bình môn đã có
            if dsDiemTrungBinhMon:
                diemTrungBinh = round(
                    sum(dsDiemTrungBinhMon)
                    / len(dsDiemTrungBinhMon),
                    2
                )
            else:
                diemTrungBinh = None

            ketQua.append({
                "maHocSinh": hs.maHocSinh,
                "hoTen": hs.hoTen,
                "diemTrungBinh": diemTrungBinh
            })

        return ketQua

    except Exception as e:
        print(f"Lỗi lấy báo cáo điểm: {e}")
        return []



# ==========================================
# LẬP BÁO CÁO TỔNG KẾT MÔN HỌC
# ==========================================

def lapBaoCaoTongKetMonHoc(maNamHoc, maMonHoc):
    try:
        quyDinh = layQuyDinh()
        diemQuaMon = float(quyDinh.get("diemQuaMon", 5))

        # Lấy tên năm học từ mã năm học
        namHoc = NamHoc.query.filter_by(
            maNamHoc=maNamHoc
        ).first()

        if not namHoc:
            return None

        tenNamHoc = namHoc.tenNamHoc

        query = (
            db.session.query(
                HocSinh.maHocSinh,
                HocSinh.hoTen,
                LopHoc.tenLop,
                func.sum(
                    Diem.giaTri * Diem.heSo
                ).label("tongDiem"),
                func.sum(Diem.heSo).label("tongHeSo")
            )
            .join(
                LopHoc,
                HocSinh.maLopHoc == LopHoc.maLopHoc
            )
            .join(
                PhanCongGiangDay,
                (PhanCongGiangDay.maLopHoc == LopHoc.maLopHoc)
                & (PhanCongGiangDay.maMonHoc == maMonHoc)
                & (PhanCongGiangDay.namHoc == tenNamHoc)
            )
            .outerjoin(
                Diem,
                (Diem.maHocSinh == HocSinh.maHocSinh)
                & (Diem.maPhanCong == PhanCongGiangDay.maPhanCong)
            )
            .filter(
                LopHoc.maNamHoc == maNamHoc
            )
            .group_by(
                HocSinh.maHocSinh,
                HocSinh.hoTen,
                LopHoc.tenLop
            )
            .order_by(HocSinh.hoTen.asc())
        )

        ketQua = query.all()
        danhSach = []

        for item in ketQua:
            diemTrungBinh = None

            if item.tongHeSo and item.tongHeSo > 0:
                diemTrungBinh = round(
                    float(item.tongDiem / item.tongHeSo), 2
                )

            if diemTrungBinh is None:
                ketQuaHocTap = "Chưa có điểm"
            elif diemTrungBinh >= diemQuaMon:
                ketQuaHocTap = "Đạt"
            else:
                ketQuaHocTap = "Chưa đạt"

            danhSach.append({
                "maHocSinh": item.maHocSinh,
                "hoTen": item.hoTen,
                "tenLop": item.tenLop,
                "diemTrungBinh": diemTrungBinh,
                "ketQua": ketQuaHocTap
            })

        tongHocSinh = len(danhSach)

        soHocSinhDat = sum(
            1 for hs in danhSach if hs["ketQua"] == "Đạt"
        )

        soHocSinhChuaDat = sum(
            1 for hs in danhSach if hs["ketQua"] == "Chưa đạt"
        )

        soHocSinhChuaCoDiem = sum(
            1 for hs in danhSach if hs["ketQua"] == "Chưa có điểm"
        )

        soHocSinhCoDiem = tongHocSinh - soHocSinhChuaCoDiem

        tyLeDat = (
            round(soHocSinhDat / soHocSinhCoDiem * 100, 2)
            if soHocSinhCoDiem > 0 else 0
        )

        return {
            "danhSach": danhSach,
            "tongHocSinh": tongHocSinh,
            "soHocSinhDat": soHocSinhDat,
            "soHocSinhChuaDat": soHocSinhChuaDat,
            "soHocSinhChuaCoDiem": soHocSinhChuaCoDiem,
            "tyLeDat": tyLeDat,
            "diemQuaMon": diemQuaMon
        }

    except Exception as e:
        print(f"Lỗi lập báo cáo tổng kết môn học: {e}")
        return None

# ============================================
# QUẢN LÝ BÁO CÁO TỔNG KẾT MÔN HỌC
# ============================================

def luuBaoCaoTongKetMonHoc(maNamHoc, maMonHoc, duLieuBaoCao):
    try:
        if not duLieuBaoCao:
            return False, "Không có dữ liệu để lưu báo cáo."

        baoCao = BaoCaoTongKetMonHoc(
            maBaoCao=f"BC{uuid.uuid4().hex[:8].upper()}",
            maNamHoc=maNamHoc,
            maMonHoc=maMonHoc,
            ngayLap=date.today(),
            duLieuBaoCao=json.dumps(
                duLieuBaoCao,
                ensure_ascii=False
            )
        )

        db.session.add(baoCao)
        db.session.commit()

        return True, "Lưu báo cáo thành công."

    except Exception as e:
        db.session.rollback()
        print(f"Lỗi lưu báo cáo: {e}")
        return False, f"Lỗi lưu báo cáo: {str(e)}"


def layDanhSachBaoCaoTongKetMonHoc():
    try:
        return BaoCaoTongKetMonHoc.query.order_by(
            BaoCaoTongKetMonHoc.ngayLap.desc()
        ).all()

    except Exception as e:
        print(f"Lỗi lấy danh sách báo cáo: {e}")
        return []


def layBaoCaoTongKetMonHocTheoMa(maBaoCao):
    try:
        if not maBaoCao:
            return None

        baoCao = BaoCaoTongKetMonHoc.query.filter_by(
            maBaoCao=maBaoCao
        ).first()

        if not baoCao:
            return None

        duLieu = json.loads(baoCao.duLieuBaoCao)

        return {
            "thongTin": baoCao,
            "duLieu": duLieu
        }

    except Exception as e:
        print(f"Lỗi đọc dữ liệu báo cáo: {e}")
        return None
