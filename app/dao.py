from app import db
from app.models import HocSinh, LopHoc, GiaoVien, GiaoVu, MonHoc, QuyDinh, NamHoc, PhanCongGiangDay, NguoiDung
from sqlalchemy import func
from datetime import date
import re
from werkzeug.security import check_password_hash, generate_password_hash


def layMaNamHocHienTai():
    hom_nay = date.today()

    nh = (
        NamHoc.query.filter(
            NamHoc.ngayBatDau.isnot(None),
            NamHoc.ngayKetThuc.isnot(None),
            NamHoc.ngayBatDau <= hom_nay,
            NamHoc.ngayKetThuc >= hom_nay,
        )
        .order_by(NamHoc.ngayBatDau.desc())
        .first()
    )
    if nh:
        return nh.maNamHoc

    ma_nh_du_kien = f"NH{hom_nay.year}"
    nh_theo_nam = NamHoc.query.filter_by(maNamHoc=ma_nh_du_kien).first()
    if nh_theo_nam:
        return nh_theo_nam.maNamHoc

    return ma_nh_du_kien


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
    if hasattr(maGiaoVien, "maGiaoVien"):
        maGiaoVien = maGiaoVien.maGiaoVien

    if not maGiaoVien:
        return {
            "lopPhuTrach": "Chưa phân công",
            "monGiangDay": "Chưa phân công",
            "tongHocSinh": 0,
        }

    ma_nh_hien_tai = layMaNamHocHienTai()

    lop_query = (
        db.session.query(LopHoc.maLopHoc, LopHoc.tenLop, LopHoc.siSoLop)
        .join(PhanCongGiangDay, PhanCongGiangDay.maLopHoc == LopHoc.maLopHoc)
        .filter(
            PhanCongGiangDay.maGiaoVien == maGiaoVien,
            LopHoc.maLopHoc.isnot(None),
        )
    )
    if ma_nh_hien_tai:
        lop_query = lop_query.filter(
            (LopHoc.maNamHoc == ma_nh_hien_tai)
            | (PhanCongGiangDay.namHoc == ma_nh_hien_tai)
        )

    lopRows = lop_query.distinct().all()

    dsTenLop = list(dict.fromkeys(row.tenLop for row in lopRows if row.tenLop))
    lopPhuTrachText = ", ".join(dsTenLop) if dsTenLop else "Chưa phân công"
    tongSiSo = sum((row.siSoLop or 0) for row in lopRows)

    monRows = (
        db.session.query(MonHoc.tenMonHoc)
        .join(PhanCongGiangDay, PhanCongGiangDay.maMonHoc == MonHoc.maMonHoc)
        .filter(
            PhanCongGiangDay.maGiaoVien == maGiaoVien,
            MonHoc.tenMonHoc.isnot(None),
        )
        .distinct()
        .all()
    )
    dsTenMon = list(dict.fromkeys(row.tenMonHoc for row in monRows if row.tenMonHoc))

    if not dsTenMon:
        gv = GiaoVien.query.filter_by(maGiaoVien=maGiaoVien).first()
        if gv and gv.monGiangDay:
            dsTenMon = [gv.monGiangDay]

    monGiangDayText = ", ".join(dsTenMon) if dsTenMon else "Chưa phân công"

    return {
        "lopPhuTrach": lopPhuTrachText,
        "monGiangDay": monGiangDayText,
        "tongHocSinh": tongSiSo,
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

def chuanHoaGioiTinh(gioiTinhRaw):
    if gioiTinhRaw is None:
        return None
    val = str(gioiTinhRaw).strip().lower()
    if val in ("1", "nam", "male", "m"):
        return 1
    if val in ("0", "nữ", "nu", "female", "f"):
        return 0
    return None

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

  gioiTinh = chuanHoaGioiTinh(gioiTinhRaw)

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
    ds_ma = HocSinh.query.with_entities(HocSinh.maHocSinh).all()
    max_so = 0

    for (ma,) in ds_ma:
        if not ma:
            continue
        match = re.fullmatch(r"HS(\d+)", ma.strip(), re.IGNORECASE)
        if match:
            max_so = max(max_so, int(match.group(1)))

    return f"HS{max_so + 1:03d}"

def layDanhSachLop(chiNamHocHienTai: bool = True):
    query = LopHoc.query
    if chiNamHocHienTai:
        ma_nh_hien_tai = layMaNamHocHienTai()
        if ma_nh_hien_tai:
            query = query.filter(LopHoc.maNamHoc == ma_nh_hien_tai)
    return query.order_by(LopHoc.khoi.asc(), LopHoc.tenLop.asc()).all()

def themHocSinh(formData: dict, maGiaoVu: str = None):
  """
    Trả về: (thanhCong: bool, thongBao: str, hocSinh: HocSinh | None)
    """
  qd = layQuyDinh()
  hopLe, thongBao, data = kiemTraThongTinHocSinh(formData, qd)
  if not hopLe:
    return False, thongBao, None

  ma_nh_du_kien = layMaNamHocHienTai()
  lopObj = None

  if data["maLopHoc"]:
    lopObj = LopHoc.query.filter_by(maLopHoc=data["maLopHoc"]).first()
    if not lopObj:
      return False, "Lớp được chọn không tồn tại.", None

    if ma_nh_du_kien and lopObj.maNamHoc != ma_nh_du_kien:
      return False, "Chỉ được xếp học sinh vào lớp thuộc năm học hiện tại.", None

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


"""LỚP HỌC  """

def sinhMaLopHoc():
  ds_lop = LopHoc.query.with_entities(LopHoc.maLopHoc).all()
  max_so = 0

  for (ma,) in ds_lop:
    if not ma:
      continue
    match = re.fullmatch(r"LH(\d+)", ma.strip(), re.IGNORECASE)
    if match:
      max_so = max(max_so, int(match.group(1)))

  return f"LH{max_so + 1:02d}"

def hienThiDanhSachLop():
  query = LopHoc.query.order_by(LopHoc.maNamHoc.desc(), LopHoc.khoi.asc(), LopHoc.tenLop.asc())
  return query.all()

def taoLopHocMoi(khoi: int, ten_lop: str, si_so_toi_da: int):
    ten_lop_chuan = (ten_lop or "").strip()
    if not ten_lop_chuan:
        return False, "Vui lòng nhập tên lớp học dạng (NH + năm)."

    if khoi not in (10, 11, 12):
        return False, "Khối lớp phải là 10, 11 hoặc 12."

    quy_dinh = QuyDinh.query.first()
    if quy_dinh and quy_dinh.siSoToiDa and si_so_toi_da > quy_dinh.siSoToiDa:
        return False, f"Sĩ số tối đa không được vượt quá {quy_dinh.siSoToiDa} học sinh/lớp."
    if si_so_toi_da <= 0:
        return False, "Sĩ số tối đa phải lớn hơn 0."

    ma_nam_hoc = layMaNamHocHienTai()

    lop_da_ton_tai = LopHoc.query.filter(
        LopHoc.maNamHoc == ma_nam_hoc,
        db.func.lower(LopHoc.tenLop) == ten_lop_chuan.lower(),
    ).first()

    if lop_da_ton_tai:
        return False, f"Lớp '{ten_lop_chuan}' đã tồn tại trong năm học hiện tại."

    lop_moi = LopHoc(
        maLopHoc=_sinhMaLopHocMoi(),
        maNamHoc=ma_nam_hoc,
        tenLop=ten_lop_chuan,
        khoi=khoi,
        siSoLop=si_so_toi_da,
    )
    db.session.add(lop_moi)
    db.session.commit()
    return True, f"Đã tạo lớp '{ten_lop_chuan}' cho năm học {ma_nam_hoc} thành công."

#Tìm kiếm
def traCuuHocSinh(ma_lop_hoc: str = "", ho_ten: str = ""):
    query = HocSinh.query.outerjoin(LopHoc, HocSinh.maLopHoc == LopHoc.maLopHoc)

    if ma_lop_hoc and ma_lop_hoc.strip():
        query = query.filter(HocSinh.maLopHoc == ma_lop_hoc.strip())

    if ho_ten and ho_ten.strip():
        query = query.filter(HocSinh.hoTen.ilike(f"%{ho_ten.strip()}%"))

    return query.order_by(HocSinh.maHocSinh.asc()).all()