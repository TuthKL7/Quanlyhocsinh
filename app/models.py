from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date,Text
from sqlalchemy.orm import relationship
from app import db  
from flask_login import UserMixin


class NguoiDung(db.Model, UserMixin):
    __tablename__=  'NguoiDung'
    maNguoiDung = Column(String(20), primary_key=True)
    hoTen = Column(String(100), nullable=False)
    chucVu = Column(String(100), nullable=True)
    email = Column(String(100), nullable=False, unique=True)
    matKhau = Column(String(255), nullable=False)

    
    giaoVu = relationship('GiaoVu', backref='nguoiDung', uselist=False, cascade='all, delete-orphan')
    giaoVien = relationship('GiaoVien', backref='nguoiDung', uselist=False, cascade='all, delete-orphan')
    quanTriVien = relationship('QuanTriVien', backref='nguoiDung', uselist=False, cascade='all, delete-orphan')

    def get_id(self):
        return str(self.maNguoiDung)

    def __str__(self):
        return self.hoTen


class GiaoVu(db.Model):
    __tablename__=  'GiaoVu'
    maGiaoVu = Column(String(20), primary_key=True)
    maNguoiDung = Column(
        String(20),
        ForeignKey('NguoiDung.maNguoiDung', ondelete='CASCADE', onupdate='CASCADE'),
        nullable=False,
        unique=True
    )

    hocSinhs = relationship('HocSinh', backref='giaoVu', lazy=True)
    phanCongs = relationship('PhanCongGiangDay', backref='giaoVu', lazy=True)

class GiaoVien(db.Model):
    __tablename__=  'GiaoVien'
    maGiaoVien = Column(String(20), primary_key=True)
    maNguoiDung = Column(
        String(20),
        ForeignKey('NguoiDung.maNguoiDung', ondelete='CASCADE', onupdate='CASCADE'),
        nullable=False,
        unique=True
    )
    monGiangDay = Column(String(100), nullable=True)
    phanCongs = relationship('PhanCongGiangDay', backref='giaoVien', lazy=True)


class QuanTriVien(db.Model):
    __tablename__=  'QuanTriVien'
    maQuanTri = Column(String(20), primary_key=True)
    maNguoiDung = Column(
        String(20),
        ForeignKey('NguoiDung.maNguoiDung', ondelete='CASCADE', onupdate='CASCADE'),
        nullable=False,
        unique=True
    )

    quyDinhs = relationship('QuyDinh', backref='quanTriVien', lazy=True)
    namHocs = relationship('NamHoc', backref='quanTriVien', lazy=True)


class QuyDinh(db.Model):
    __tablename__ = 'QuyDinh'
    maQuyDinh = Column(String(20), primary_key=True)
    maQuanTri = Column(
        String(20),
        ForeignKey('QuanTriVien.maQuanTri', ondelete='SET NULL', onupdate='CASCADE'),
        nullable=True
    )
    tuoiToiThieu = Column(Integer, nullable=False)
    tuoiToiDa = Column(Integer, nullable=False)
    siSoToiDa = Column(Integer, nullable=False)
    diemQuaMon = Column(Float, nullable=False)
    soLopToiThieuMoiKhoi = Column(Integer, nullable=False)


class NamHoc(db.Model):
    __tablename__=  'NamHoc'
    maNamHoc = Column(String(20), primary_key=True)
    maQuanTri = Column(
        String(20),
        ForeignKey('QuanTriVien.maQuanTri', ondelete='SET NULL', onupdate='CASCADE'),
        nullable=True
    )
    tenNamHoc = Column(String(50), nullable=False)
    ngayBatDau = Column(Date, nullable=True)
    ngayKetThuc = Column(Date, nullable=True)

    lopHocs = relationship('LopHoc', backref='namHoc', lazy=True)

    def __str__(self):
        return self.tenNamHoc


class LopHoc(db.Model):
    __tablename__=  'LopHoc'
    maLopHoc = Column(String(20), primary_key=True)
    maNamHoc = Column(
        String(20),
        ForeignKey('NamHoc.maNamHoc', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    tenLop = Column(String(50), nullable=False)
    khoi = Column(Integer, nullable=False)
    siSoLop = Column(Integer, nullable=False, default=0)

    hocSinhs = relationship('HocSinh', backref='lopHoc', lazy=True)
    phanCongs = relationship('PhanCongGiangDay', backref='lopHoc', lazy=True)

    def __str__(self):
        return self.tenLop


class HocSinh(db.Model):
    __tablename__=  'HocSinh'
    maHocSinh = Column(String(20), primary_key=True)
    maGiaoVu = Column(
        String(20),
        ForeignKey('GiaoVu.maGiaoVu', ondelete='SET NULL', onupdate='CASCADE'),
        nullable=True
    )
    maLopHoc = Column(
        String(20),
        ForeignKey('LopHoc.maLopHoc', ondelete='SET NULL', onupdate='CASCADE'),
        nullable=True
    )
    hoTen = Column(String(100), nullable=False)
    ngaySinh = Column(Date, nullable=True)
    gioiTinh = Column(Integer, nullable=True)
    diaChi = Column(String(255), nullable=True)
    soDienThoai = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)

    diems = relationship('Diem', backref='hocSinh', lazy=True, cascade='all, delete-orphan')

    def __str__(self):
        return self.hoTen


class MonHoc(db.Model):
    __tablename__=  'MonHoc'
    maMonHoc = Column(String(20), primary_key=True)
    tenMonHoc = Column(String(100), nullable=False)

    phanCongs = relationship('PhanCongGiangDay', backref='monHoc', lazy=True)

    def __str__(self):
        return self.tenMonHoc


class PhanCongGiangDay(db.Model):
    __tablename__=  'PhanCongGiangDay'
    maPhanCong = Column(String(20), primary_key=True)
    maGiaoVu = Column(
        String(20),
        ForeignKey('GiaoVu.maGiaoVu', ondelete='SET NULL', onupdate='CASCADE'),
        nullable=True
    )
    maGiaoVien = Column(
        String(20),
        ForeignKey('GiaoVien.maGiaoVien', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    maLopHoc = Column(
        String(20),
        ForeignKey('LopHoc.maLopHoc', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    maMonHoc = Column(
        String(20),
        ForeignKey('MonHoc.maMonHoc', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    namHoc = Column(String(20), nullable=False)
    hocKy = Column(Integer, nullable=False)

    diems = relationship('Diem', backref='phanCong', lazy=True, cascade='all, delete-orphan')


class Diem(db.Model):
    __tablename__=  'Diem'
    maDiem = Column(String(20), primary_key=True)
    maHocSinh = Column(
        String(20),
        ForeignKey('HocSinh.maHocSinh', ondelete='CASCADE', onupdate='CASCADE'),
        nullable=False
    )
    maPhanCong = Column(
        String(20),
        ForeignKey('PhanCongGiangDay.maPhanCong', ondelete='CASCADE', onupdate='CASCADE'),
        nullable=False
    )
    loaiDiem = Column(String(50), nullable=False)
    giaTri = Column(Float, nullable=False)
    heSo = Column(Float, nullable=False)
    ngayNhap = Column(Date, nullable=True)

class BaoCaoTongKetMonHoc(db.Model):
    __tablename__ = 'BaoCaoTongKetMonHoc'

    maBaoCao = Column(String(20), primary_key=True)

    maNamHoc = Column(
        String(20),
        ForeignKey('NamHoc.maNamHoc'),
        nullable=False
    )

    maMonHoc = Column(
        String(20),
        ForeignKey('MonHoc.maMonHoc'),
        nullable=False
    )

    ngayLap = Column(Date, nullable=False)

    # Lưu toàn bộ kết quả báo cáo dưới dạng chuỗi JSON
    duLieuBaoCao = Column(Text, nullable=False)

    namHocObj = relationship('NamHoc')
    monHocObj = relationship('MonHoc')
if __name__ == '__main__':
    db.create_all()