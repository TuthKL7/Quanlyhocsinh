from app import db
from app.models import HocSinh, LopHoc, GiaoVien, GiaoVu, MonHoc, QuyDinh, NamHoc, PhanCongGiangDay, NguoiDung
from sqlalchemy import func
from datetime import date
import uuid
from werkzeug.security import check_password_hash, generate_password_hash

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
    qd = QuyDinh.query.order_by(QuyDinh.maQuyDinh.desc()).first()
    if qd:
        return{
            "tuoiToiThieu": qd.tuoiToiThieu,
            "tuoiToiDa": qd.tuoiToiDa,
            "siSoToiDa": qd.siSoToiDa,
            "soLopToiThieuMoiKhoi":qd.soLopToiThieuMoiKhoi
        }
    return {
        "tuoiToiThieu": 15,
        "tuoiToiDa": 20,
        "siSoToiDa": 40,
        "siSoToiThieuMoiKhoi": 1
    }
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


def kiemTraSiSoLop(lopObj: LopHoc, soHocSinhThemMoi: int, quyDinh: dict):
  siSoHienTai = HocSinh.query.filter_by(maLopHoc=lopObj.maLopHoc).count()
  siSoToiDa = (
      lopObj.siSoLop
      if (lopObj.siSoLop and lopObj.siSoLop > 0)
      else quyDinh["siSoToiDa"]
  )
  # Lưu ý: nếu lopObj.siSoLop là sĩ số hiện tại thì dùng quyDinh["siSoToiDa"] làm trần tối đa
  siSoToiDa = quyDinh["siSoToiDa"]
  if siSoHienTai + soHocSinhThemMoi > siSoToiDa:
    return (
        False,
        (
            f"Lớp {lopObj.tenLop} hiện đã đủ sĩ số."
        ),
    )
  return True, "Sĩ số hợp lệ."


def capNhatSiSoLop(maLopHoc: str):
  lopObj = layLopTheoMa(maLopHoc)
  if lopObj:
    lopObj.siSoLop = HocSinh.query.filter_by(maLopHoc=maLopHoc).count()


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