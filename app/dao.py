from app import db
from app.models import HocSinh, LopHoc, GiaoVien, GiaoVu, MonHoc, QuyDinh, NamHoc, PhanCongGiangDay, NguoiDung, Diem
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


# ==========================================
# QUẢN LÝ MÔN HỌC
# ==========================================

# Lấy toàn bộ danh sách môn học
def layDanhSachMonHoc():
    return MonHoc.query.order_by(MonHoc.maMonHoc.asc()).all()


# Tìm môn học theo mã
def layMonHocTheoMa(maMonHoc):
    return MonHoc.query.filter_by(maMonHoc=maMonHoc).first()


# Tìm kiếm môn học theo mã hoặc tên
def timKiemMonHoc(tuKhoa):
    return MonHoc.query.filter(
        (MonHoc.maMonHoc.ilike(f"%{tuKhoa}%")) |
        (MonHoc.tenMonHoc.ilike(f"%{tuKhoa}%"))
    ).order_by(MonHoc.maMonHoc.asc()).all()


# Thêm môn học mới
def themMonHoc(maMonHoc, tenMonHoc):
    maMonHoc = (maMonHoc or "").strip()
    tenMonHoc = (tenMonHoc or "").strip()

    # Kiểm tra dữ liệu đầu vào
    if not maMonHoc or not tenMonHoc:
        return False, "Vui lòng nhập đầy đủ mã và tên môn học."

    # Kiểm tra mã môn học đã tồn tại
    if layMonHocTheoMa(maMonHoc):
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


# Cập nhật thông tin môn học
def capNhatMonHoc(maMonHoc, tenMonHoc):
    monHoc = layMonHocTheoMa(maMonHoc)

    if not monHoc:
        return False, "Không tìm thấy môn học."

    tenMonHoc = (tenMonHoc or "").strip()

    if not tenMonHoc:
        return False, "Tên môn học không được để trống."

    try:
        monHoc.tenMonHoc = tenMonHoc
        db.session.commit()

        return True, "Cập nhật môn học thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi cập nhật môn học: {str(e)}"


# Xóa môn học
def xoaMonHoc(maMonHoc):
    monHoc = layMonHocTheoMa(maMonHoc)

    if not monHoc:
        return False, "Không tìm thấy môn học."

    try:
        db.session.delete(monHoc)
        db.session.commit()

        return True, "Xóa môn học thành công."

    except Exception:
        db.session.rollback()
        return False, (
            "Không thể xóa môn học này vì có thể đang được "
            "sử dụng trong phân công giảng dạy."
        )

# ==========================================
# QUẢN LÝ NĂM HỌC
# ==========================================

# Lấy danh sách tất cả năm học trong database
def layDanhSachNamHoc():

    # Sắp xếp năm học theo ngày bắt đầu giảm dần
    # Năm học mới hơn sẽ được hiển thị trước
    dsNamHoc = NamHoc.query.order_by(
        NamHoc.ngayBatDau.desc()
    ).all()

    # Trả về danh sách năm học
    return dsNamHoc

#Lấy năm học hiện tại

def layNamHocHienTai():

    # Lấy ngày hiện tại từ máy chủ
    homNay = date.today()

    # Tìm năm học có ngày hiện tại nằm trong khoảng
    # từ ngày bắt đầu đến ngày kết thúc
    namHoc = NamHoc.query.filter(
        NamHoc.ngayBatDau <= homNay,
        NamHoc.ngayKetThuc >= homNay
    ).order_by(
        NamHoc.ngayBatDau.desc()
    ).first()

    # Trả về năm học tìm được
    # Nếu không có thì trả về None
    return namHoc

# Lấy năm học theo mã

def layNamHocTheoMa(maNamHoc):

    # Tìm năm học có mã trùng với mã được truyền vào
    # Nếu không tìm thấy, kết quả trả về là None
    return NamHoc.query.filter_by(
        maNamHoc=maNamHoc
    ).first()


# Tìm kiếm năm học

def timKiemNamHoc(tuKhoa):

    # Loại bỏ khoảng trắng thừa
    tuKhoa = (tuKhoa or "").strip()

    # Nếu không nhập từ khóa thì trả về toàn bộ danh sách
    if not tuKhoa:
        return layDanhSachNamHoc()

    # Tìm kiếm theo mã năm học hoặc tên năm học
    # ilike hỗ trợ tìm kiếm không phân biệt chữ hoa, chữ thường
    dsNamHoc = NamHoc.query.filter(
        (NamHoc.maNamHoc.ilike(f"%{tuKhoa}%")) |
        (NamHoc.tenNamHoc.ilike(f"%{tuKhoa}%"))
    ).order_by(
        NamHoc.ngayBatDau.desc()
    ).all()

    return dsNamHoc


# Thêm năm học

def themNamHoc(maNamHoc, tenNamHoc, ngayBatDau, ngayKetThuc, maQuanTri=None):

    # Loại bỏ khoảng trắng thừa
    maNamHoc = (maNamHoc or "").strip()
    tenNamHoc = (tenNamHoc or "").strip()

    # Kiểm tra mã và tên năm học
    if not maNamHoc or not tenNamHoc:
        return False, "Vui lòng nhập đầy đủ mã và tên năm học."

    # Kiểm tra mã năm học đã tồn tại chưa
    if layNamHocTheoMa(maNamHoc):
        return False, "Mã năm học đã tồn tại."

    try:
        # Chuyển chuỗi ngày thành kiểu date
        # Ví dụ: "2026-09-05" thành date(2026, 9, 5)
        ngayBatDau = date.fromisoformat(ngayBatDau) if ngayBatDau else None
        ngayKetThuc = date.fromisoformat(ngayKetThuc) if ngayKetThuc else None

        # Kiểm tra ngày bắt đầu và ngày kết thúc
        if ngayBatDau and ngayKetThuc:
            if ngayBatDau >= ngayKetThuc:
                return False, "Ngày bắt đầu phải trước ngày kết thúc."

        # Tạo đối tượng năm học mới
        namHoc = NamHoc(
            maNamHoc=maNamHoc,
            maQuanTri=maQuanTri,
            tenNamHoc=tenNamHoc,
            ngayBatDau=ngayBatDau,
            ngayKetThuc=ngayKetThuc
        )

        # Thêm năm học vào phiên làm việc của database
        db.session.add(namHoc)

        # Lưu dữ liệu vào database
        db.session.commit()

        return True, "Thêm năm học thành công."

    except ValueError:
        # Xử lý khi ngày tháng nhập không đúng định dạng
        db.session.rollback()
        return False, "Ngày tháng không hợp lệ."

    except Exception as e:
        # Hủy thao tác nếu xảy ra lỗi
        db.session.rollback()
        return False, f"Lỗi khi thêm năm học: {str(e)}"


# Cập nhật năm học

def capNhatNamHoc(maNamHoc, tenNamHoc, ngayBatDau, ngayKetThuc):

    # Tìm năm học cần cập nhật
    namHoc = layNamHocTheoMa(maNamHoc)

    # Kiểm tra năm học có tồn tại không
    if not namHoc:
        return False, "Không tìm thấy năm học."

    # Kiểm tra tên năm học
    tenNamHoc = (tenNamHoc or "").strip()

    if not tenNamHoc:
        return False, "Tên năm học không được để trống."

    try:
        # Chuyển đổi ngày tháng
        ngayBatDau = date.fromisoformat(ngayBatDau) if ngayBatDau else None
        ngayKetThuc = date.fromisoformat(ngayKetThuc) if ngayKetThuc else None

        # Kiểm tra ngày bắt đầu phải trước ngày kết thúc
        if ngayBatDau and ngayKetThuc:
            if ngayBatDau >= ngayKetThuc:
                return False, "Ngày bắt đầu phải trước ngày kết thúc."

        # Cập nhật thông tin năm học
        namHoc.tenNamHoc = tenNamHoc
        namHoc.ngayBatDau = ngayBatDau
        namHoc.ngayKetThuc = ngayKetThuc

        # Lưu thay đổi vào database
        db.session.commit()

        return True, "Cập nhật năm học thành công."

    except ValueError:
        db.session.rollback()
        return False, "Ngày tháng không hợp lệ."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi cập nhật năm học: {str(e)}"


# Xóa năm học

def xoaNamHoc(maNamHoc):

    # Tìm năm học cần xóa
    namHoc = layNamHocTheoMa(maNamHoc)

    # Kiểm tra năm học có tồn tại không
    if not namHoc:
        return False, "Không tìm thấy năm học."

    # Lấy năm học hiện tại dựa trên ngày tháng
    namHocHienTai = layNamHocHienTai()

    # Không cho phép xóa năm học hiện tại
    if namHocHienTai and namHocHienTai.maNamHoc == maNamHoc:
        return False, "Không thể xóa năm học hiện tại."

    try:
        # Xóa năm học khỏi database
        db.session.delete(namHoc)

        # Lưu thao tác xóa
        db.session.commit()

        return True, "Xóa năm học thành công."

    except Exception:
        # Hoàn tác nếu năm học đang được lớp học sử dụng
        db.session.rollback()

        return False, (
            "Không thể xóa năm học này vì vẫn còn lớp học "
            "đang sử dụng năm học đó."
        )

# ==========================================
# QUẢN LÝ TÀI KHOẢN
# ==========================================

# Sinh mã tài khoản tự động
def sinhMaTaiKhoan(model, tenTruong, tienTo):
    soLuong = db.session.query(
        getattr(model, tenTruong)
    ).count()

    maMoi = f"{tienTo}{soLuong + 1:04d}"

    # Kiểm tra mã đã tồn tại chưa
    while model.query.filter_by(
        **{tenTruong: maMoi}
    ).first():
        maMoi = f"{tienTo}{uuid.uuid4().hex[:6].upper()}"

    return maMoi


# Lấy danh sách tất cả tài khoản
def layDanhSachTaiKhoan():
    return NguoiDung.query.order_by(
        NguoiDung.maNguoiDung.asc()
    ).all()


# Tìm tài khoản theo mã
def layTaiKhoanTheoMa(maNguoiDung):
    if not maNguoiDung:
        return None

    return NguoiDung.query.filter_by(
        maNguoiDung=maNguoiDung
    ).first()


# Tìm kiếm tài khoản theo mã, họ tên, email hoặc chức vụ
def timKiemTaiKhoan(tuKhoa):
    tuKhoa = (tuKhoa or "").strip()

    if not tuKhoa:
        return layDanhSachTaiKhoan()

    return NguoiDung.query.filter(
        (NguoiDung.maNguoiDung.ilike(f"%{tuKhoa}%")) |
        (NguoiDung.hoTen.ilike(f"%{tuKhoa}%")) |
        (NguoiDung.email.ilike(f"%{tuKhoa}%")) |
        (NguoiDung.chucVu.ilike(f"%{tuKhoa}%"))
    ).order_by(
        NguoiDung.maNguoiDung.asc()
    ).all()


# Kiểm tra email đã được sử dụng chưa
def kiemTraEmailTaiKhoan(email, maNguoiDung=None):
    truyVan = NguoiDung.query.filter(
        func.lower(NguoiDung.email) == email.lower()
    )

    if maNguoiDung:
        truyVan = truyVan.filter(
            NguoiDung.maNguoiDung != maNguoiDung
        )

    return truyVan.first() is not None


# Tạo tài khoản giáo viên
def taoTaiKhoanGiaoVien(hoTen, email, matKhau, monGiangDay=None):
    hoTen = (hoTen or "").strip()
    email = (email or "").strip()
    matKhau = (matKhau or "").strip()
    monGiangDay = (monGiangDay or "").strip() or None

    if not hoTen or not email or not matKhau:
        return False, "Vui lòng nhập đầy đủ họ tên, email và mật khẩu."

    if kiemTraEmailTaiKhoan(email):
        return False, "Email này đã được sử dụng."

    try:
        maNguoiDung = sinhMaTaiKhoan(
            NguoiDung, "maNguoiDung", "ND"
        )

        maGiaoVien = sinhMaTaiKhoan(
            GiaoVien, "maGiaoVien", "GV"
        )

        # Tạo tài khoản người dùng
        nguoiDung = NguoiDung(
            maNguoiDung=maNguoiDung,
            hoTen=hoTen,
            chucVu="Giáo viên",
            email=email,
            matKhau=generate_password_hash(matKhau)
        )

        # Tạo thông tin giáo viên tương ứng
        giaoVien = GiaoVien(
            maGiaoVien=maGiaoVien,
            maNguoiDung=maNguoiDung,
            monGiangDay=monGiangDay
        )

        db.session.add(nguoiDung)
        db.session.add(giaoVien)
        db.session.commit()

        return True, "Tạo tài khoản giáo viên thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi tạo tài khoản giáo viên: {str(e)}"


# Tạo tài khoản giáo vụ
def taoTaiKhoanGiaoVu(hoTen, email, matKhau):
    hoTen = (hoTen or "").strip()
    email = (email or "").strip()
    matKhau = (matKhau or "").strip()

    if not hoTen or not email or not matKhau:
        return False, "Vui lòng nhập đầy đủ họ tên, email và mật khẩu."

    if kiemTraEmailTaiKhoan(email):
        return False, "Email này đã được sử dụng."

    try:
        maNguoiDung = sinhMaTaiKhoan(
            NguoiDung, "maNguoiDung", "ND"
        )

        maGiaoVu = sinhMaTaiKhoan(
            GiaoVu, "maGiaoVu", "GQ"
        )

        # Tạo tài khoản người dùng
        nguoiDung = NguoiDung(
            maNguoiDung=maNguoiDung,
            hoTen=hoTen,
            chucVu="Giáo vụ",
            email=email,
            matKhau=generate_password_hash(matKhau)
        )

        # Tạo thông tin giáo vụ tương ứng
        giaoVu = GiaoVu(
            maGiaoVu=maGiaoVu,
            maNguoiDung=maNguoiDung
        )

        db.session.add(nguoiDung)
        db.session.add(giaoVu)
        db.session.commit()

        return True, "Tạo tài khoản giáo vụ thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi tạo tài khoản giáo vụ: {str(e)}"


# Cập nhật thông tin tài khoản
def capNhatTaiKhoan(maNguoiDung, hoTen, email, matKhau=None):
    nguoiDung = layTaiKhoanTheoMa(maNguoiDung)

    if not nguoiDung:
        return False, "Không tìm thấy tài khoản."

    hoTen = (hoTen or "").strip()
    email = (email or "").strip()
    matKhau = (matKhau or "").strip()

    if not hoTen or not email:
        return False, "Họ tên và email không được để trống."

    if kiemTraEmailTaiKhoan(email, maNguoiDung):
        return False, "Email này đã được sử dụng bởi tài khoản khác."

    try:
        nguoiDung.hoTen = hoTen
        nguoiDung.email = email

        # Chỉ cập nhật mật khẩu khi người dùng nhập mật khẩu mới
        if matKhau:
            nguoiDung.matKhau = generate_password_hash(matKhau)

        db.session.commit()

        return True, "Cập nhật tài khoản thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi cập nhật tài khoản: {str(e)}"


# Xóa tài khoản
def xoaTaiKhoan(maNguoiDung):
    nguoiDung = layTaiKhoanTheoMa(maNguoiDung)

    if not nguoiDung:
        return False, "Không tìm thấy tài khoản."

    try:
        db.session.delete(nguoiDung)
        db.session.commit()

        return True, "Xóa tài khoản thành công."

    except Exception:
        db.session.rollback()

        return False, (
            "Không thể xóa tài khoản này vì dữ liệu liên quan "
            "đang được sử dụng hoặc có ràng buộc trong hệ thống."
        )
# ==================================================
# CẬP NHẬT QUY ĐỊNH
# ==================================================

def capNhatQuyDinh(tuoiToiThieu, tuoiToiDa, siSoToiDa, maQuanTri=None):

    try:
        tuoiToiThieu = int(tuoiToiThieu)
        tuoiToiDa = int(tuoiToiDa)
        siSoToiDa = int(siSoToiDa)

    except (ValueError, TypeError):
        return False, "Các giá trị quy định phải là số nguyên."

    # Kiểm tra tính hợp lệ
    if tuoiToiThieu < 1:
        return False, "Tuổi tối thiểu phải lớn hơn 0."

    if tuoiToiDa < 1:
        return False, "Tuổi tối đa phải lớn hơn 0."

    if tuoiToiThieu > tuoiToiDa:
        return False, "Tuổi tối thiểu không được lớn hơn tuổi tối đa."

    if siSoToiDa < 1:
        return False, "Sĩ số tối đa phải lớn hơn 0."

    try:
        qd = QuyDinh.query.order_by(
            QuyDinh.maQuyDinh.desc()
        ).first()

        if not qd:
            maQuyDinh = "QD" + uuid.uuid4().hex[:8].upper()

            qd = QuyDinh(
                maQuyDinh=maQuyDinh,
                maQuanTri=maQuanTri,
                tuoiToiThieu=tuoiToiThieu,
                tuoiToiDa=tuoiToiDa,
                siSoToiDa=siSoToiDa,
                diemQuaMon=5,
                soLopToiThieuMoiKhoi=1
            )

            db.session.add(qd)

        else:
            qd.tuoiToiThieu = tuoiToiThieu
            qd.tuoiToiDa = tuoiToiDa
            qd.siSoToiDa = siSoToiDa

            if maQuanTri:
                qd.maQuanTri = maQuanTri

        db.session.commit()

        return True, "Cập nhật quy định thành công."

    except Exception as e:
        db.session.rollback()
        return False, f"Lỗi khi cập nhật quy định: {str(e)}"


# ==========================================================
# QUẢN LÝ ĐIỂM GIÁO VIÊN
# ==========================================================

# Quy định hệ số điểm
HE_SO_DIEM = {
    "15P": 1,
    "1T": 2,
    "THI": 3
}


# ----------------------------------------------------------
# 1. LẤY DANH SÁCH PHÂN CÔNG CỦA GIÁO VIÊN
# ----------------------------------------------------------

def layPhanCongGiaoVien(maGiaoVien):
    """
    Lấy các lớp, môn học, học kỳ và năm học
    mà giáo viên được phân công.
    """

    return (
        PhanCongGiangDay.query
        .filter_by(maGiaoVien=maGiaoVien)
        .all()
    )


# ----------------------------------------------------------
# 2. KIỂM TRA PHÂN CÔNG CỦA GIÁO VIÊN
# ----------------------------------------------------------
def layPhanCongTheoMaGiaoVien(maGiaoVien, maPhanCong):
    """
    Kiểm tra phân công có tồn tại và có thuộc
    giáo viên đang đăng nhập hay không.
    """

    return (
        PhanCongGiangDay.query
        .filter_by(
            maPhanCong=maPhanCong,
            maGiaoVien=maGiaoVien
        )
        .first()
    )




def layHocSinhNhapDiem(maGiaoVien, maPhanCong):
    """
    Lấy danh sách học sinh thuộc lớp được phân công
    và các điểm đã nhập của từng học sinh.
    """

    phanCong = layPhanCongTheoMaGiaoVien(
        maGiaoVien,
        maPhanCong
    )

    if not phanCong:
        return None, "Không tìm thấy phân công giảng dạy."

    dsHocSinh = (
        HocSinh.query
        .filter_by(maLopHoc=phanCong.maLopHoc)
        .order_by(HocSinh.hoTen.asc())
        .all()
    )

    ketQua = []

    for hocSinh in dsHocSinh:

        dsDiem = (
            Diem.query
            .filter_by(
                maHocSinh=hocSinh.maHocSinh,
                maPhanCong=maPhanCong
            )
            .order_by(Diem.ngayNhap.asc(), Diem.maDiem.asc())
            .all()
        )

        diem15P = []
        diem1T = []
        diemThi = []

        for diem in dsDiem:

            if diem.loaiDiem == "15P":
                diem15P.append(float(diem.giaTri))

            elif diem.loaiDiem == "1T":
                diem1T.append(float(diem.giaTri))

            elif diem.loaiDiem == "THI":
                diemThi.append(float(diem.giaTri))

        ketQua.append({
            "maHocSinh": hocSinh.maHocSinh,
            "hoTen": hocSinh.hoTen,
            "diem15P": diem15P,
            "diem1T": diem1T,
            "diemThi": diemThi
        })

    return ketQua, None



# ----------------------------------------------------------
# 4. KIỂM TRA DỮ LIỆU ĐIỂM
# ----------------------------------------------------------

def kiemTraDuLieuDiem(dsDiem):
    """
    Kiểm tra dữ liệu điểm trước khi lưu.
    Điểm phải nằm trong khoảng từ 0 đến 10.
    """

    if not isinstance(dsDiem, list):
        return False, "Dữ liệu điểm không hợp lệ."

    for hocSinh in dsDiem:

        if not isinstance(hocSinh, dict):
            return False, "Thông tin học sinh không hợp lệ."

        for loaiDiem, gioiHan in [
            ("15P", 5),
            ("1T", 3),
            ("THI", 1)
        ]:

            danhSach = hocSinh.get(loaiDiem, [])

            if danhSach is None:
                danhSach = []

            if not isinstance(danhSach, list):
                return False, f"Dữ liệu điểm {loaiDiem} không hợp lệ."

            if len(danhSach) > gioiHan:
                return False, (
                    f"Số cột điểm {loaiDiem} vượt quá "
                    f"quy định ({gioiHan} cột)."
                )

            for giaTri in danhSach:

                if giaTri is None or giaTri == "":
                    continue

                try:
                    diem = float(giaTri)
                except (TypeError, ValueError):
                    return False, "Điểm phải là số."

                if diem < 0 or diem > 10:
                    return False, "Điểm phải nằm trong khoảng từ 0 đến 10."

    return True, "Dữ liệu hợp lệ."



def luuDiemHocSinh(maGiaoVien, maPhanCong, dsDiem):
    """
    Lưu điểm của học sinh theo phân công giảng dạy.

    Mỗi học sinh gồm:
    - 15P: danh sách điểm kiểm tra 15 phút.
    - 1T: danh sách điểm kiểm tra một tiết.
    - THI: danh sách điểm thi.
    """

    phanCong = layPhanCongTheoMaGiaoVien(
        maGiaoVien,
        maPhanCong
    )

    if not phanCong:
        return False, "Bạn không có quyền nhập điểm cho phân công này."

    hopLe, thongBao = kiemTraDuLieuDiem(dsDiem)

    if not hopLe:
        return False, thongBao

    # Lấy danh sách học sinh thuộc lớp được phân công
    maHocSinhHopLe = {
        hocSinh.maHocSinh
        for hocSinh in HocSinh.query.filter_by(
            maLopHoc=phanCong.maLopHoc
        ).all()
    }

    # Kiểm tra học sinh được gửi lên có thuộc lớp không
    for hocSinh in dsDiem:

        maHocSinh = hocSinh.get("maHocSinh")

        if maHocSinh not in maHocSinhHopLe:
            return False, "Có học sinh không thuộc lớp được phân công."

    try:

        for hocSinh in dsDiem:

            maHocSinh = hocSinh["maHocSinh"]

            # Xóa điểm cũ của học sinh trong phân công này
            Diem.query.filter_by(
                maHocSinh=maHocSinh,
                maPhanCong=maPhanCong
            ).delete(synchronize_session=False)

            # Thêm lại toàn bộ điểm được gửi lên
            for loaiDiem in ["15P", "1T", "THI"]:

                danhSach = hocSinh.get(loaiDiem, [])

                if danhSach is None:
                    danhSach = []

                for giaTri in danhSach:

                    if giaTri is None or giaTri == "":
                        continue

                    diemMoi = Diem(
                        maDiem=uuid.uuid4().hex[:20],
                        maHocSinh=maHocSinh,
                        maPhanCong=maPhanCong,
                        loaiDiem=loaiDiem,
                        giaTri=float(giaTri),
                        heSo=HE_SO_DIEM[loaiDiem],
                        ngayNhap=date.today()
                    )

                    db.session.add(diemMoi)

        db.session.commit()

        return True, "Đã lưu điểm thành công."

    except Exception as e:

        db.session.rollback()

        print("Lỗi lưu điểm:", e)

        return False, "Có lỗi xảy ra khi lưu điểm."



def layBaoCaoDiemTrungBinhLop(maGiaoVien, maLopHoc, namHoc):
    """
    Lấy báo cáo điểm trung bình cả năm của lớp.

    - Giáo viên phải được phân công dạy lớp trong năm học.
    - Lấy điểm tất cả các môn của lớp, không chỉ môn của giáo viên hiện tại.
    - ĐTB HK = (TB 15P + 2 * TB 1T + 3 * TB THI) / 6.
    - ĐTB năm = (HK1 + 2 * HK2) / 3.
    - Thiếu điểm một loại hoặc thiếu một học kỳ thì không tính ĐTB năm.
    """

    if not maGiaoVien or not maLopHoc or not namHoc:
        return None, "Vui lòng chọn đầy đủ lớp và năm học."

    # Kiểm tra lớp có tồn tại không.
    lopHoc = LopHoc.query.filter_by(
        maLopHoc=maLopHoc
    ).first()

    if not lopHoc:
        return None, "Không tìm thấy lớp học."

    # Lấy tất cả phân công của lớp trong năm học.
    dsPhanCong = (
        PhanCongGiangDay.query
        .filter_by(
            maLopHoc=maLopHoc,
            namHoc=namHoc
        )
        .all()
    )

    if not dsPhanCong:
        return None, "Không tìm thấy phân công giảng dạy của lớp trong năm học này."

    # Kiểm tra giáo viên hiện tại có được phân công dạy lớp không.
    coPhanCong = any(
        pc.maGiaoVien == maGiaoVien
        for pc in dsPhanCong
    )

    if not coPhanCong:
        return None, "Bạn không có quyền xem báo cáo của lớp này."

    # Gom phân công theo môn và học kỳ.
    phanCongTheoMon = {}

    for pc in dsPhanCong:
        maMon = pc.maMonHoc

        if maMon not in phanCongTheoMon:
            phanCongTheoMon[maMon] = {
                "tenMonHoc": (
                    pc.monHoc.tenMonHoc
                    if pc.monHoc else maMon
                ),
                "HK1": None,
                "HK2": None
            }

        hocKy = str(pc.hocKy)

        if hocKy in ("1", "HK1"):
            phanCongTheoMon[maMon]["HK1"] = pc.maPhanCong

        elif hocKy in ("2", "HK2"):
            phanCongTheoMon[maMon]["HK2"] = pc.maPhanCong

    # Lấy danh sách học sinh của lớp.
    dsHocSinh = (
        HocSinh.query
        .filter_by(maLopHoc=maLopHoc)
        .order_by(
            HocSinh.maHocSinh.asc()
        )
        .all()
    )

    if not dsHocSinh:
        return None, "Lớp này chưa có học sinh."

    # Lấy toàn bộ điểm của các phân công trong lớp.
    dsMaPhanCong = [
        pc.maPhanCong
        for pc in dsPhanCong
    ]

    dsDiem = (
        Diem.query
        .filter(
            Diem.maPhanCong.in_(dsMaPhanCong)
        )
        .all()
    )

    # Gom điểm theo học sinh và phân công.
    diemTheoHocSinh = {}

    for diem in dsDiem:
        khoa = (
            diem.maHocSinh,
            diem.maPhanCong
        )

        if khoa not in diemTheoHocSinh:
            diemTheoHocSinh[khoa] = {
                "15P": [],
                "1T": [],
                "THI": []
            }

        if diem.loaiDiem in diemTheoHocSinh[khoa]:
            diemTheoHocSinh[khoa][diem.loaiDiem].append(
                float(diem.giaTri)
            )

    # Tính điểm trung bình một học kỳ.
    def tinhDiemHocKy(maHocSinh, maPhanCong):

        if not maPhanCong:
            return None

        ds = diemTheoHocSinh.get(
            (maHocSinh, maPhanCong),
            {
                "15P": [],
                "1T": [],
                "THI": []
            }
        )

        diem15P = ds["15P"]
        diem1T = ds["1T"]
        diemThi = ds["THI"]

        # Thiếu một trong ba loại điểm thì không tính.
        if not diem15P or not diem1T or not diemThi:
            return None

        tb15P = sum(diem15P) / len(diem15P)
        tb1T = sum(diem1T) / len(diem1T)
        tbThi = sum(diemThi) / len(diemThi)

        return (tb15P + 2 * tb1T + 3 * tbThi) / 6

    # Tính điểm từng học sinh.
    ketQuaHocSinh = []

    for hocSinh in dsHocSinh:

        diemTheoMon = {}
        dsDiemNam = []

        for maMon, thongTinMon in phanCongTheoMon.items():

            diemHK1 = tinhDiemHocKy(
                hocSinh.maHocSinh,
                thongTinMon["HK1"]
            )

            diemHK2 = tinhDiemHocKy(
                hocSinh.maHocSinh,
                thongTinMon["HK2"]
            )

            # Chỉ tính điểm năm khi có đủ hai học kỳ.
            if diemHK1 is not None and diemHK2 is not None:

                diemNam = (
                    diemHK1 + 2 * diemHK2
                ) / 3

                diemNam = round(diemNam, 2)
                dsDiemNam.append(diemNam)

            else:
                diemNam = None

            diemTheoMon[maMon] = diemNam

        # Tính điểm trung bình chung của học sinh.
        dtbChung = (
            round(
                sum(dsDiemNam) / len(dsDiemNam),
                2
            )
            if dsDiemNam else None
        )

        ketQuaHocSinh.append({
            "maHocSinh": hocSinh.maHocSinh,
            "hoTen": hocSinh.hoTen,
            "diemTheoMon": diemTheoMon,
            "dtbChung": dtbChung
        })

    # Tính điểm trung bình từng môn của cả lớp.
    dtbToanLopTheoMon = {}

    for maMon in phanCongTheoMon:

        dsDiemMon = [
            hs["diemTheoMon"][maMon]
            for hs in ketQuaHocSinh
            if hs["diemTheoMon"][maMon] is not None
        ]

        dtbToanLopTheoMon[maMon] = (
            round(
                sum(dsDiemMon) / len(dsDiemMon),
                2
            )
            if dsDiemMon else None
        )

    # Tính điểm trung bình chung toàn lớp.
    dsDiemChung = [
        hs["dtbChung"]
        for hs in ketQuaHocSinh
        if hs["dtbChung"] is not None
    ]

    dtbChungToanLop = (
        round(
            sum(dsDiemChung) / len(dsDiemChung),
            2
        )
        if dsDiemChung else None
    )

    return {
        "tenLop": lopHoc.tenLop,
        "namHoc": namHoc,

        "dsMonHoc": [
            {
                "maMonHoc": maMon,
                "tenMonHoc": thongTin["tenMonHoc"]
            }
            for maMon, thongTin in phanCongTheoMon.items()
        ],

        "dsHocSinh": ketQuaHocSinh,

        "dtbToanLopTheoMon": dtbToanLopTheoMon,

        "dtbChungToanLop": dtbChungToanLop

    }, None
