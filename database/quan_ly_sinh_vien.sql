DROP DATABASE IF EXISTS quan_ly_hoc_sinh_db;

-- Mới chạy lần đầu thì chạy từ đây
CREATE DATABASE IF NOT EXISTS quan_ly_hoc_sinh_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE quan_ly_hoc_sinh_db;


CREATE TABLE NguoiDung (
    maNguoiDung VARCHAR(20) PRIMARY KEY,
    hoTen VARCHAR(100) NOT NULL,
    chucVu VARCHAR(100),
    email VARCHAR(100) NOT NULL UNIQUE,
    matKhau VARCHAR(255) NOT NULL
) ENGINE=InnoDB;


CREATE TABLE GiaoVu (
    maGiaoVu VARCHAR(20) PRIMARY KEY,
    maNguoiDung VARCHAR(20) NOT NULL UNIQUE,
    CONSTRAINT fk_giaovu_nguoidung FOREIGN KEY (maNguoiDung)
        REFERENCES NguoiDung(maNguoiDung) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE GiaoVien (
    maGiaoVien VARCHAR(20) PRIMARY KEY,
    maNguoiDung VARCHAR(20) NOT NULL UNIQUE,
    monGiangDay VARCHAR(100),
    CONSTRAINT fk_giaovien_nguoidung FOREIGN KEY (maNguoiDung)
        REFERENCES NguoiDung(maNguoiDung) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE QuanTriVien (
    maQuanTri VARCHAR(20) PRIMARY KEY,
    maNguoiDung VARCHAR(20) NOT NULL UNIQUE,
    CONSTRAINT fk_quantri_nguoidung FOREIGN KEY (maNguoiDung)
        REFERENCES NguoiDung(maNguoiDung) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;


CREATE TABLE QuyDinh (
    maQuyDinh VARCHAR(20) PRIMARY KEY,
    maQuanTri VARCHAR(20),
    tuoiToiThieu INT NOT NULL,
    tuoiToiDa INT NOT NULL,
    siSoToiDa INT NOT NULL,
    diemQuaMon DOUBLE NOT NULL,
    soLopToiThieuMoiKhoi INT NOT NULL,
    CONSTRAINT fk_quydinh_quantri FOREIGN KEY (maQuanTri)
        REFERENCES QuanTriVien(maQuanTri) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE NamHoc (
    maNamHoc VARCHAR(20) PRIMARY KEY,
    maQuanTri VARCHAR(20),
    tenNamHoc VARCHAR(50) NOT NULL,
    ngayBatDau DATE,
    ngayKetThuc DATE,
    CONSTRAINT fk_namhoc_quantri FOREIGN KEY (maQuanTri)
        REFERENCES QuanTriVien(maQuanTri) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;


CREATE TABLE LopHoc (
    maLopHoc VARCHAR(20) PRIMARY KEY,
    maNamHoc VARCHAR(20) NOT NULL,
    tenLop VARCHAR(50) NOT NULL,
    khoi INT NOT NULL,
    siSoLop INT NOT NULL DEFAULT 0,
    CONSTRAINT fk_lophoc_namhoc FOREIGN KEY (maNamHoc)
        REFERENCES NamHoc(maNamHoc) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;


CREATE TABLE HocSinh (
    maHocSinh VARCHAR(20) PRIMARY KEY,
    maGiaoVu VARCHAR(20),
    maLopHoc VARCHAR(20),
    hoTen VARCHAR(100) NOT NULL,
    ngaySinh DATE,
    gioiTinh INT,
    diaChi VARCHAR(255),
    soDienThoai VARCHAR(20),
    email VARCHAR(100),
    CONSTRAINT fk_hocsinh_giaovu FOREIGN KEY (maGiaoVu)
        REFERENCES GiaoVu(maGiaoVu) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_hocsinh_lophoc FOREIGN KEY (maLopHoc)
        REFERENCES LopHoc(maLopHoc) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;


CREATE TABLE MonHoc (
    maMonHoc VARCHAR(20) PRIMARY KEY,
    tenMonHoc VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE PhanCongGiangDay (
    maPhanCong VARCHAR(20) PRIMARY KEY,
    maGiaoVu VARCHAR(20),
    maGiaoVien VARCHAR(20) NOT NULL,
    maLopHoc VARCHAR(20) NOT NULL,
    maMonHoc VARCHAR(20) NOT NULL,
    namHoc VARCHAR(20) NOT NULL,
    hocKy INT NOT NULL,
    CONSTRAINT fk_pc_giaovu FOREIGN KEY (maGiaoVu)
        REFERENCES GiaoVu(maGiaoVu) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_pc_giaovien FOREIGN KEY (maGiaoVien)
        REFERENCES GiaoVien(maGiaoVien) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_pc_lophoc FOREIGN KEY (maLopHoc)
        REFERENCES LopHoc(maLopHoc) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_pc_monhoc FOREIGN KEY (maMonHoc)
        REFERENCES MonHoc(maMonHoc) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;


CREATE TABLE Diem (
    maDiem VARCHAR(20) PRIMARY KEY,
    maHocSinh VARCHAR(20) NOT NULL,
    maPhanCong VARCHAR(20) NOT NULL,
    loaiDiem VARCHAR(50) NOT NULL,
    giaTri FLOAT NOT NULL,
    heSo FLOAT NOT NULL,
    ngayNhap DATE,
    CONSTRAINT fk_diem_hocsinh FOREIGN KEY (maHocSinh)
        REFERENCES HocSinh(maHocSinh) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_diem_phancong FOREIGN KEY (maPhanCong)
        REFERENCES PhanCongGiangDay(maPhanCong) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

INSERT INTO NguoiDung (maNguoiDung, hoTen,chucVu, email, matKhau) VALUES
('ND01', 'Bùi Thanh Tùng', 'Quản trị viên', 'thanhtung.qt@truong.edu.vn', 'buithanhtung'),
('ND02', 'Đỗ Khánh Ly','Quản trị viên', 'khanhly.qt@truong.edu.vn', 'dokhanhly'),
('ND03', 'Nguyễn Minh Anh','Giáo vụ', 'minhanh.gvu@truong.edu.vn', 'nguyenminhanh'),
('ND04', 'Trần Thu Thảo','Giáo vụ', 'thuthao.gvu@truong.edu.vn', 'tranthuthao'),
('ND05', 'Lê Hoàng Nam','Giáo vụ', 'hoangnam.gvu@truong.edu.vn', 'lehoangnam'),
('ND06', 'Phạm Thị Lan','Giáo viên', 'thilan.gvu@truong.edu.vn', 'phamthilan'),
('ND07', 'Võ Quốc Bảo','Giáo viên', 'quocbao.gvu@truong.edu.vn', 'voquocbao'),
('ND08', 'Đặng Ngọc Mai','Giáo viên', 'ngocmai.gv@truong.edu.vn', 'dangngocmai'),
('ND09', 'Hoàng Đức Huy','Giáo viên', 'duchuy.gv@truong.edu.vn', 'hoangduchuy'),
('ND10', 'Phan Mỹ Duyên','Giáo viên', 'myduyen.gv@truong.edu.vn', 'phanmyduyen'),
('ND11', 'Ngô Gia Bảo','Giáo viên', 'giabao.gv@truong.edu.vn', 'ngogiabao'),
('ND12', 'Dương Hải Yến','Giáo viên', 'haiyen.gv@truong.edu.vn', 'duonghaiyen'),
('ND13', 'Lý Quốc Việt','Giáo viên', 'quocviet.gv@truong.edu.vn', 'lyquocviet'),
('ND14', 'Trịnh Kim Ngân','Giáo viên', 'kimngan.gv@truong.edu.vn', 'trinhkimngan'),
('ND15', 'Đoàn Văn Hùng','Giáo viên', 'vanhung.gv@truong.edu.vn', 'doanvanhung'),
('ND16', 'Mai Thanh Hà','Giáo viên', 'thanhha.gv@truong.edu.vn', 'maithanhha'),
('ND17', 'Tạ Minh Tuấn','Giáo viên', 'minhtuan.gv@truong.edu.vn', 'taminhtuan'),
('ND18', 'Hồ Bảo Trâm','Giáo viên', 'baotram.nd@truong.edu.vn', 'hobaotram'),
('ND19', 'Châu Nhật Hoàng','Giáo viên', 'nhathoang.nd@truong.edu.vn', 'chaunhathoang'),
('ND20', 'Lưu Phương Thảo','Giáo viên', 'phuongthao.nd@truong.edu.vn', 'luuphuongthao');


INSERT INTO QuanTriVien (maQuanTri, maNguoiDung) VALUES
('QT01', 'ND01');


INSERT INTO GiaoVu (maGiaoVu, maNguoiDung) VALUES
('GVU01', 'ND03'),
('GVU02', 'ND04'),
('GVU03', 'ND05');

INSERT INTO GiaoVien (maGiaoVien, maNguoiDung, monGiangDay) VALUES
('GV01', 'ND08', 'Toán học'),
('GV02', 'ND09', 'Ngữ văn'),
('GV03', 'ND10', 'Tiếng Anh'),
('GV04', 'ND11', 'Vật lý'),
('GV05', 'ND12', 'Hóa học'),
('GV06', 'ND13', 'Sinh học'),
('GV07', 'ND14', 'Lịch sử'),
('GV08', 'ND15', 'Địa lý'),
('GV09', 'ND16', 'Tin học'),
('GV10', 'ND17', 'Giáo dục công dân');


INSERT INTO QuyDinh (maQuyDinh, maQuanTri, tuoiToiThieu, tuoiToiDa, siSoToiDa, diemQuaMon, soLopToiThieuMoiKhoi) VALUES
('QD01', 'QT01', 15, 20, 40, 5.0,1);

INSERT INTO NamHoc (maNamHoc, maQuanTri, tenNamHoc, ngayBatDau, ngayKetThuc) VALUES
('NH2020', 'QT01', '2020-2021', '2020-09-05', '2021-05-28'),
('NH2021', 'QT01', '2021-2022', '2021-09-05', '2022-05-28'),
('NH2022', 'QT01', '2022-2023', '2022-09-05', '2023-05-28'),
('NH2023', 'QT01', '2023-2024', '2023-09-05', '2024-05-28'),
('NH2024', 'QT01', '2024-2025', '2024-09-05', '2025-05-28'),
('NH2025', 'QT01', '2025-2026', '2025-09-05', '2026-05-28'),
('NH2026', 'QT01', '2026-2027', '2026-09-05', '2027-05-28'),
('NH2027', 'QT01', '2027-2028', '2027-09-05', '2028-05-28'),
('NH2028', 'QT01', '2028-2029', '2028-09-05', '2029-05-28'),
('NH2029', 'QT01', '2029-2030', '2029-09-05', '2030-05-28');


INSERT INTO LopHoc (maLopHoc, maNamHoc, tenLop, khoi, siSoLop) VALUES
('LH01', 'NH2024', '10A1', 10, 35),
('LH02', 'NH2024', '10A2', 10, 34),
('LH03', 'NH2024', '10A3', 10, 36),
('LH04', 'NH2024', '11A1', 11, 33),
('LH05', 'NH2024', '11A2', 11, 35),
('LH06', 'NH2024', '11A3', 11, 32),
('LH07', 'NH2024', '12A1', 12, 37),
('LH08', 'NH2024', '12A2', 12, 35),
('LH09', 'NH2024', '12A3', 12, 34),
('LH10', 'NH2024', '12A4', 12, 33),
('LH11', 'NH2025', '10A1', 10, 36),
('LH12', 'NH2025', '10A2', 10, 35),
('LH13', 'NH2025', '10A3', 10, 34),
('LH14', 'NH2025', '11A1', 11, 35),
('LH15', 'NH2025', '11A2', 11, 36),
('LH16', 'NH2025', '11A3', 11, 33),
('LH17', 'NH2025', '12A1', 12, 38),
('LH18', 'NH2025', '12A2', 12, 36),
('LH19', 'NH2025', '12A3', 12, 35),
('LH20', 'NH2025', '12A4', 12, 34),
('LH21', 'NH2026', '10A1', 10, 38),
('LH22', 'NH2026', '10A2', 10, 37),
('LH23', 'NH2026', '10A3', 10, 36),
('LH24', 'NH2026', '11A1', 11, 37),
('LH25', 'NH2026', '11A2', 11, 35),
('LH26', 'NH2026', '11A3', 11, 34),
('LH27', 'NH2026', '12A1', 12, 39),
('LH28', 'NH2026', '12A2', 12, 37),
('LH29', 'NH2026', '12A3', 12, 36),
('LH30', 'NH2026', '12A4', 12, 35);
INSERT INTO MonHoc (maMonHoc, tenMonHoc) VALUES
('MH01', 'Toán học'),
('MH02', 'Ngữ văn'),
('MH03', 'Tiếng Anh'),
('MH04', 'Vật lý'),
('MH05', 'Hóa học'),
('MH06', 'Sinh học'),
('MH07', 'Lịch sử'),
('MH08', 'Địa lý'),
('MH09', 'Tin học'),
('MH10', 'Giáo dục công dân');

INSERT INTO PhanCongGiangDay (maPhanCong, maGiaoVu, maGiaoVien, maLopHoc, maMonHoc, namHoc, hocKy) VALUES
('PC01', 'GVU01', 'GV01', 'LH01', 'MH01', '2024-2025', 1),
('PC02', 'GVU01', 'GV02', 'LH02', 'MH02', '2024-2025', 1),
('PC03', 'GVU01', 'GV03', 'LH03', 'MH03', '2024-2025', 1),
('PC04', 'GVU02', 'GV04', 'LH04', 'MH04', '2024-2025', 1),
('PC05', 'GVU02', 'GV05', 'LH05', 'MH05', '2024-2025', 1),
('PC06', 'GVU02', 'GV06', 'LH06', 'MH06', '2024-2025', 1),
('PC07', 'GVU03', 'GV07', 'LH07', 'MH07', '2024-2025', 1),
('PC08', 'GVU03', 'GV08', 'LH08', 'MH08', '2024-2025', 1),
('PC09', 'GVU03', 'GV09', 'LH09', 'MH09', '2024-2025', 1),
('PC10', 'GVU03', 'GV10', 'LH10', 'MH10', '2024-2025', 1),
('PC11', 'GVU01', 'GV01', 'LH11', 'MH01', '2025-2026', 1),
('PC12', 'GVU01', 'GV02', 'LH12', 'MH02', '2025-2026', 1),
('PC13', 'GVU01', 'GV03', 'LH13', 'MH03', '2025-2026', 1),
('PC14', 'GVU02', 'GV04', 'LH14', 'MH04', '2025-2026', 1),
('PC15', 'GVU02', 'GV05', 'LH15', 'MH05', '2025-2026', 1),
('PC16', 'GVU02', 'GV06', 'LH16', 'MH06', '2025-2026', 1),
('PC17', 'GVU03', 'GV07', 'LH17', 'MH07', '2025-2026', 1),
('PC18', 'GVU03', 'GV08', 'LH18', 'MH08', '2025-2026', 1),
('PC19', 'GVU03', 'GV09', 'LH19', 'MH09', '2025-2026', 1),
('PC20', 'GVU03', 'GV10', 'LH20', 'MH10', '2025-2026', 1),
('PC21', 'GVU01', 'GV01', 'LH21', 'MH01', '2026-2027', 1),
('PC22', 'GVU01', 'GV02', 'LH22', 'MH02', '2026-2027', 1),
('PC23', 'GVU01', 'GV03', 'LH23', 'MH03', '2026-2027', 1),
('PC24', 'GVU02', 'GV04', 'LH24', 'MH04', '2026-2027', 1),
('PC25', 'GVU02', 'GV05', 'LH25', 'MH05', '2026-2027', 1),
('PC26', 'GVU02', 'GV06', 'LH26', 'MH06', '2026-2027', 1),
('PC27', 'GVU03', 'GV07', 'LH27', 'MH07', '2026-2027', 1),
('PC28', 'GVU03', 'GV08', 'LH28', 'MH08', '2026-2027', 1),
('PC29', 'GVU03', 'GV09', 'LH29', 'MH09', '2026-2027', 1),
('PC30', 'GVU03', 'GV10', 'LH30', 'MH10', '2026-2027', 1),
('PC31', 'GVU01', 'GV01', 'LH01', 'MH01', '2024-2025', 2),
('PC32', 'GVU01', 'GV02', 'LH02', 'MH02', '2024-2025', 2),
('PC33', 'GVU01', 'GV03', 'LH03', 'MH03', '2024-2025', 2),
('PC34', 'GVU02', 'GV04', 'LH04', 'MH04', '2024-2025', 2),
('PC35', 'GVU02', 'GV05', 'LH05', 'MH05', '2024-2025', 2),
('PC36', 'GVU02', 'GV06', 'LH06', 'MH06', '2024-2025', 2),
('PC37', 'GVU03', 'GV07', 'LH07', 'MH07', '2024-2025', 2),
('PC38', 'GVU03', 'GV08', 'LH08', 'MH08', '2024-2025', 2),
('PC39', 'GVU03', 'GV09', 'LH09', 'MH09', '2024-2025', 2),
('PC40', 'GVU03', 'GV10', 'LH10', 'MH10', '2024-2025', 2),
('PC41', 'GVU01', 'GV01', 'LH11', 'MH01', '2025-2026', 2),
('PC42', 'GVU01', 'GV02', 'LH12', 'MH02', '2025-2026', 2),
('PC43', 'GVU01', 'GV03', 'LH13', 'MH03', '2025-2026', 2),
('PC44', 'GVU02', 'GV04', 'LH14', 'MH04', '2025-2026', 2),
('PC45', 'GVU02', 'GV05', 'LH15', 'MH05', '2025-2026', 2),
('PC46', 'GVU02', 'GV06', 'LH16', 'MH06', '2025-2026', 2),
('PC47', 'GVU03', 'GV07', 'LH17', 'MH07', '2025-2026', 2),
('PC48', 'GVU03', 'GV08', 'LH18', 'MH08', '2025-2026', 2),
('PC49', 'GVU03', 'GV09', 'LH19', 'MH09', '2025-2026', 2),
('PC50', 'GVU03', 'GV10', 'LH20', 'MH10', '2025-2026', 2);

INSERT INTO HocSinh (maHocSinh, maGiaoVu, maLopHoc, hoTen, ngaySinh, gioiTinh, diaChi, soDienThoai, email) VALUES
('HS001', 'GVU01', 'LH01', 'Nguyễn Minh Anh', '2009-01-12', 0, 'Quận 1, TP.HCM', '0901000001', 'hs001nguyenminhanh@gmail.com'),
('HS002', 'GVU01', 'LH02', 'Trần Ngọc Vy', '2009-01-23', 0, 'Quận 2, TP.HCM', '0901000002', 'hs002tranngocvy@gmail.com'),
('HS003', 'GVU01', 'LH03', 'Lê Gia Huy', '2009-02-03', 1, 'Quận 3, TP.HCM', '0901000003', 'hs003legiahuy@gmail.com'),
('HS004', 'GVU01', 'LH04', 'Phạm Bảo Kiệt', '2009-02-14', 1, 'Quận 4, TP.HCM', '0901000004', 'hs004phambaokiet@gmail.com'),
('HS005', 'GVU01', 'LH05', 'Võ Thảo Nhi', '2009-02-25', 0, 'Quận 5, TP.HCM', '0901000005', 'hs005vothaonhi@gmail.com'),
('HS006', 'GVU02', 'LH06', 'Đặng Tuấn Linh', '2009-03-08', 1, 'Quận 6, TP.HCM', '0901000006', 'hs006dangtuanlinh@gmail.com'),
('HS007', 'GVU02', 'LH07', 'Bùi Khánh Dũng', '2009-03-19', 1, 'Quận 7, TP.HCM', '0901000007', 'hs007buikhanhdung@gmail.com'),
('HS008', 'GVU02', 'LH08', 'Đỗ Phương Trang', '2009-03-30', 0, 'Quận 8, TP.HCM', '0901000008', 'hs008dophuongtrang@gmail.com'),
('HS009', 'GVU02', 'LH09', 'Hoàng Minh Khoa', '2009-04-10', 1, 'Quận 9, TP.HCM', '0901000009', 'hs009hoangminhkhoa@gmail.com'),
('HS010', 'GVU02', 'LH10', 'Phan Ngọc Hà', '2009-04-21', 0, 'Quận 10, TP.HCM', '0901000010', 'hs010phanngocha@gmail.com'),
('HS011', 'GVU03', 'LH11', 'Nguyễn Gia Anh', '2009-05-02', 1, 'Quận 11, TP.HCM', '0901000011', 'hs011nguyengiaanh@gmail.com'),
('HS012', 'GVU03', 'LH12', 'Trần Bảo Vy', '2009-05-13', 0, 'Quận 12, TP.HCM', '0901000012', 'hs012tranbaovy@gmail.com'),
('HS013', 'GVU03', 'LH13', 'Lê Thảo Huy', '2009-05-24', 1, 'Quận 1, TP.HCM', '0901000013', 'hs013lethaohuy@gmail.com'),
('HS014', 'GVU03', 'LH14', 'Phạm Tuấn Kiệt', '2009-06-04', 1, 'Quận 2, TP.HCM', '0901000014', 'hs014phamtuankiet@gmail.com'),
('HS015', 'GVU03', 'LH15', 'Võ Khánh Nhi', '2009-06-15', 0, 'Quận 3, TP.HCM', '0901000015', 'hs015vokhanhnhi@gmail.com'),
('HS016', 'GVU02', 'LH16', 'Đặng Phương Linh', '2009-06-26', 0, 'Quận 4, TP.HCM', '0901000016', 'hs016dangphuonglinh@gmail.com'),
('HS017', 'GVU01', 'LH17', 'Bùi Minh Dũng', '2009-07-07', 1, 'Quận 5, TP.HCM', '0901000017', 'hs017buiminhdung@gmail.com'),
('HS018', 'GVU03', 'LH18', 'Đỗ Ngọc Trang', '2009-07-18', 0, 'Quận 6, TP.HCM', '0901000018', 'hs018dongoctrang@gmail.com'),
('HS019', 'GVU02', 'LH19', 'Hoàng Gia Khoa', '2009-07-29', 1, 'Quận 7, TP.HCM', '0901000019', 'hs019hoanggiakhoa@gmail.com'),
('HS020', 'GVU01', 'LH20', 'Phan Bảo Hà', '2009-08-09', 0, 'Quận 8, TP.HCM', '0901000020', 'hs020phanbaoha@gmail.com'),
('HS021', 'GVU02', 'LH21', 'Nguyễn Thảo Anh', '2009-08-20', 0, 'Quận 9, TP.HCM', '0901000021', 'hs021nguyenthaoanh@gmail.com'),
('HS022', 'GVU03', 'LH22', 'Trần Tuấn Vy', '2009-08-31', 0, 'Quận 10, TP.HCM', '0901000022', 'hs022trantuanvy@gmail.com'),
('HS023', 'GVU01', 'LH23', 'Lê Khánh Huy', '2009-09-11', 1, 'Quận 11, TP.HCM', '0901000023', 'hs023lekhanhhuy@gmail.com'),
('HS024', 'GVU03', 'LH24', 'Phạm Phương Kiệt', '2009-09-22', 1, 'Quận 12, TP.HCM', '0901000024', 'hs024phamphuongkiet@gmail.com'),
('HS025', 'GVU02', 'LH25', 'Võ Minh Nhi', '2009-10-03', 0, 'Quận 1, TP.HCM', '0901000025', 'hs025vominhnhi@gmail.com'),
('HS026', 'GVU01', 'LH26', 'Đặng Ngọc Linh', '2009-10-14', 0, 'Quận 2, TP.HCM', '0901000026', 'hs026dangngoclinh@gmail.com'),
('HS027', 'GVU01', 'LH27', 'Bùi Gia Dũng', '2009-10-25', 1, 'Quận 3, TP.HCM', '0901000027', 'hs027buigiadung@gmail.com'),
('HS028', 'GVU01', 'LH28', 'Đỗ Bảo Trang', '2009-11-05', 0, 'Quận 4, TP.HCM', '0901000028', 'hs028dobaotrang@gmail.com'),
('HS029', 'GVU01', 'LH29', 'Hoàng Thảo Khoa', '2009-11-16', 1, 'Quận 5, TP.HCM', '0901000029', 'hs029hoangthaokhoa@gmail.com'),
('HS030', 'GVU01', 'LH30', 'Phan Tuấn Hà', '2009-11-27', 1, 'Quận 6, TP.HCM', '0901000030', 'hs030phantuanha@gmail.com'),
('HS031', 'GVU02', 'LH01', 'Nguyễn Khánh Anh', '2009-12-08', 0, 'Quận 7, TP.HCM', '0901000031', 'hs031nguyenkhanhanh@gmail.com'),
('HS032', 'GVU02', 'LH02', 'Trần Phương Vy', '2009-12-19', 0, 'Quận 8, TP.HCM', '0901000032', 'hs032tranphuongvy@gmail.com'),
('HS033', 'GVU02', 'LH03', 'Lê Minh Huy', '2009-12-30', 1, 'Quận 9, TP.HCM', '0901000033', 'hs033leminhhuy@gmail.com'),
('HS034', 'GVU02', 'LH04', 'Phạm Ngọc Kiệt', '2010-01-10', 1, 'Quận 10, TP.HCM', '0901000034', 'hs034phamngockiet@gmail.com'),
('HS035', 'GVU02', 'LH05', 'Võ Gia Nhi', '2010-01-21', 0, 'Quận 11, TP.HCM', '0901000035', 'hs035vogianhi@gmail.com'),
('HS036', 'GVU03', 'LH06', 'Đặng Bảo Linh', '2010-02-01', 0, 'Quận 12, TP.HCM', '0901000036', 'hs036dangbaolinh@gmail.com'),
('HS037', 'GVU03', 'LH07', 'Bùi Thảo Dũng', '2010-02-12', 1, 'Quận 1, TP.HCM', '0901000037', 'hs037buithaodung@gmail.com'),
('HS038', 'GVU03', 'LH08', 'Đỗ Tuấn Trang', '2010-02-23', 1, 'Quận 2, TP.HCM', '0901000038', 'hs038dotuantrang@gmail.com'),
('HS039', 'GVU03', 'LH09', 'Hoàng Khánh Khoa', '2010-03-06', 1, 'Quận 3, TP.HCM', '0901000039', 'hs039hoangkhanhkhoa@gmail.com'),
('HS040', 'GVU03', 'LH10', 'Phan Phương Hà', '2010-03-17', 0, 'Quận 4, TP.HCM', '0901000040', 'hs040phanphuongha@gmail.com'),
('HS041', 'GVU01', 'LH11', 'Nguyễn Minh Anh', '2010-03-28', 0, 'Quận 5, TP.HCM', '0901000041', 'hs041nguyenminhanh@gmail.com'),
('HS042', 'GVU03', 'LH12', 'Trần Ngọc Vy', '2010-04-08', 0, 'Quận 6, TP.HCM', '0901000042', 'hs042tranngocvy@gmail.com'),
('HS043', 'GVU02', 'LH13', 'Lê Gia Huy', '2010-04-19', 1, 'Quận 7, TP.HCM', '0901000043', 'hs043legiahuy@gmail.com'),
('HS044', 'GVU03', 'LH14', 'Phạm Bảo Kiệt', '2010-04-30', 1, 'Quận 8, TP.HCM', '0901000044', 'hs044phambaokiet@gmail.com'),
('HS045', 'GVU01', 'LH15', 'Võ Thảo Nhi', '2010-05-11', 0, 'Quận 9, TP.HCM', '0901000045', 'hs045vothaonhi@gmail.com'),
('HS046', 'GVU03', 'LH16', 'Đặng Tuấn Linh', '2010-05-22', 1, 'Quận 10, TP.HCM', '0901000046', 'hs046dangtuanlinh@gmail.com'),
('HS047', 'GVU02', 'LH17', 'Bùi Khánh Dũng', '2010-06-02', 1, 'Quận 11, TP.HCM', '0901000047', 'hs047buikhanhdung@gmail.com'),
('HS048', 'GVU01', 'LH18', 'Đỗ Phương Trang', '2010-06-13', 0, 'Quận 12, TP.HCM', '0901000048', 'hs048dophuongtrang@gmail.com'),
('HS049', 'GVU03', 'LH19', 'Hoàng Minh Khoa', '2010-06-24', 1, 'Quận 1, TP.HCM', '0901000049', 'hs049hoangminhkhoa@gmail.com'),
('HS050', 'GVU02', 'LH20', 'Phan Ngọc Hà', '2010-07-05', 0, 'Quận 2, TP.HCM', '0901000050', 'hs050phanngocha@gmail.com');

INSERT INTO Diem (maDiem, maHocSinh, maPhanCong, loaiDiem, giaTri, heSo, ngayNhap) VALUES
('D001', 'HS001', 'PC01', '15 phut', 8.5, 1.0, '2026-10-02'),
('D002', 'HS002', 'PC02', ' 1 tiet', 7.5, 2.0, '2026-10-03'),
('D003', 'HS003', 'PC03', 'Thi hoc ky', 9.0, 3.0, '2026-10-04'),
('D004', 'HS004', 'PC04', '15 phut', 6.5, 1.0, '2026-10-05'),
('D005', 'HS005', 'PC05', '1 tiet', 8.0, 2.0, '2026-10-06'),
('D006', 'HS006', 'PC06', 'Thi hoc ky', 7.0, 3.0, '2026-10-07'),
('D007', 'HS007', 'PC07', '15 phut', 9.5, 1.0, '2026-10-08'),
('D008', 'HS008', 'PC08', '1 tiet', 6.0, 2.0, '2026-10-09'),
('D009', 'HS009', 'PC09', 'Thi hoc ky', 8.5, 3.0, '2026-10-10'),
('D010', 'HS010', 'PC10', '15 phut', 7.5, 1.0, '2026-10-11'),
('D011', 'HS011', 'PC11', '1 tiet', 8.0, 2.0, '2026-10-12'),
('D012', 'HS012', 'PC12', 'Thi hoc ky', 8.5, 3.0, '2026-10-13'),
('D013', 'HS013', 'PC13', '15 phut', 7.0, 1.0, '2026-10-14'),
('D014', 'HS014', 'PC14', '1 tiet', 9.0, 2.0, '2026-10-15'),
('D015', 'HS015', 'PC15', 'Thi hoc ky', 6.5, 3.0, '2026-10-16'),
('D016', 'HS016', 'PC16', '15 phut', 8.5, 1.0, '2026-10-17'),
('D017', 'HS017', 'PC17', '1 tiet', 7.5, 2.0, '2026-10-18'),
('D018', 'HS018', 'PC18', 'Thi hoc ky', 8.0, 3.0, '2026-10-19'),
('D019', 'HS019', 'PC19', '15 phut', 9.0, 1.0, '2026-10-20'),
('D020', 'HS020', 'PC20', '1 tiet', 7.0, 2.0, '2026-10-21'),
('D021', 'HS021', 'PC21', 'Thi hoc ky', 8.0, 3.0, '2026-10-22'),
('D022', 'HS022', 'PC22', '15 phut', 8.5, 1.0, '2026-10-23'),
('D023', 'HS023', 'PC23', '1 tiet', 7.5, 2.0, '2026-10-24'),
('D024', 'HS024', 'PC24', 'Thi hoc ky', 9.0, 3.0, '2026-10-25'),
('D025', 'HS025', 'PC25', '15 phut', 6.5, 1.0, '2026-10-26'),
('D026', 'HS026', 'PC26', '1 tiet', 8.0, 2.0, '2026-10-27'),
('D027', 'HS027', 'PC27', 'Thi hoc ky', 7.5, 3.0, '2026-10-28'),
('D028', 'HS028', 'PC28', '15 phut', 8.5, 1.0, '2026-10-29'),
('D029', 'HS029', 'PC29', '1 tiet', 9.5, 2.0, '2026-10-30'),
('D030', 'HS030', 'PC30', 'Thi hoc ky', 7.0, 3.0, '2026-10-31'),
('D031', 'HS031', 'PC31', '15 phut', 8.0, 1.0, '2026-11-01'),
('D032', 'HS032', 'PC32', '1 tiet', 7.0, 2.0, '2026-11-02'),
('D033', 'HS033', 'PC33', 'Thi hoc ky', 8.5, 3.0, '2026-11-03'),
('D034', 'HS034', 'PC34', '15 phut', 9.0, 1.0, '2026-11-04'),
('D035', 'HS035', 'PC35', '1 tiet', 6.5, 2.0, '2026-11-05'),
('D036', 'HS036', 'PC36', 'Thi hoc ky', 7.5, 3.0, '2026-11-06'),
('D037', 'HS037', 'PC37', '15 phut', 8.5, 1.0, '2026-11-07'),
('D038', 'HS038', 'PC38', '1 tiet', 8.0, 2.0, '2026-11-08'),
('D039', 'HS039', 'PC39', 'Thi hoc ky', 9.0, 3.0, '2026-11-09'),
('D040', 'HS040', 'PC40', '15 phut', 7.5, 1.0, '2026-11-10'),
('D041', 'HS041', 'PC41', '1 tiet', 8.5, 2.0, '2026-11-11'),
('D042', 'HS042', 'PC42', 'Thi hoc ky', 7.0, 3.0, '2026-11-12'),
('D043', 'HS043', 'PC43', '15 phut', 8.0, 1.0, '2026-11-13'),
('D044', 'HS044', 'PC44', '1 tiet', 9.0, 2.0, '2026-11-14'),
('D045', 'HS045', 'PC45', 'Thi hoc ky', 6.5, 3.0, '2026-11-15'),
('D046', 'HS046', 'PC46', '15 phut', 7.5, 1.0, '2026-11-16'),
('D047', 'HS047', 'PC47', '1 tiet', 8.5, 2.0, '2026-11-17'),
('D048', 'HS048', 'PC48', 'Thi hoc ky', 8.0, 3.0, '2026-11-18'),
('D049', 'HS049', 'PC49', '15 phut', 9.5, 1.0, '2026-11-19'),
('D050', 'HS050', 'PC50', '1 tiet', 7.5, 2.0, '2026-11-20'),
('D051', 'HS001', 'PC31', '15 phut', 8.0, 1.0, '2026-11-21'),
('D052', 'HS002', 'PC32', '1 tiet', 8.5, 2.0, '2026-11-22'),
('D053', 'HS003', 'PC33', 'Thi hoc ky', 9.0, 3.0, '2026-11-23'),
('D054', 'HS004', 'PC34', '15 phut', 7.0, 1.0, '2026-11-24'),
('D055', 'HS005', 'PC35', '1 tiet', 8.0, 2.0, '2026-11-25'),
('D056', 'HS006', 'PC36', 'Thi hoc ky', 7.5, 3.0, '2026-11-26'),
('D057', 'HS007', 'PC37', '15 phut', 9.0, 1.0, '2026-11-27'),
('D058', 'HS008', 'PC38', '1 tiet', 6.5, 2.0, '2026-11-28'),
('D059', 'HS009', 'PC39', 'Thi hoc ky', 8.5, 3.0, '2026-11-29'),
('D060', 'HS010', 'PC40', '15 phut', 8.0, 1.0, '2026-11-30'),
('D061', 'HS011', 'PC41', '1 tiet', 7.5, 2.0, '2026-12-01'),
('D062', 'HS012', 'PC42', 'Thi hoc ky', 8.5, 3.0, '2026-12-02'),
('D063', 'HS013', 'PC43', '15 phut', 7.0, 1.0, '2026-12-03'),
('D064', 'HS014', 'PC44', '1 tiet', 9.0, 2.0, '2026-12-04'),
('D065', 'HS015', 'PC45', 'Thi hoc ky', 6.0, 3.0, '2026-12-05'),
('D066', 'HS016', 'PC46', '15 phut', 8.5, 1.0, '2026-12-06'),
('D067', 'HS017', 'PC47', '1 tiet', 8.0, 2.0, '2026-12-07'),
('D068', 'HS018', 'PC48', 'Thi hoc ky', 7.5, 3.0, '2026-12-08'),
('D069', 'HS019', 'PC49', '15 phut', 9.0, 1.0, '2026-12-09'),
('D070', 'HS020', 'PC50', '1 tiet', 7.0, 2.0, '2026-12-10'),
('D071', 'HS021', 'PC01', 'Thi hoc ky', 8.5, 3.0, '2026-12-11'),
('D072', 'HS022', 'PC02', '15 phut', 8.0, 1.0, '2026-12-12'),
('D073', 'HS023', 'PC03', '1 tiet', 7.5, 2.0, '2026-12-13'),
('D074', 'HS024', 'PC04', 'Thi hoc ky', 9.0, 3.0, '2026-12-14'),
('D075', 'HS025', 'PC05', '15 phut', 6.5, 1.0, '2026-12-15'),
('D076', 'HS026', 'PC06', '1 tiet', 8.0, 2.0, '2026-12-16'),
('D077', 'HS027', 'PC07', 'Thi hoc ky', 7.5, 3.0, '2026-12-17'),
('D078', 'HS028', 'PC08', '15 phut', 8.5, 1.0, '2026-12-18'),
('D079', 'HS029', 'PC09', '1 tiet', 9.5, 2.0, '2026-12-19'),
('D080', 'HS030', 'PC10', 'Thi hoc ky', 7.0, 3.0, '2026-12-20'),
('D081', 'HS031', 'PC11', '15 phut', 8.0, 1.0, '2026-12-21'),
('D082', 'HS032', 'PC12', '1 tiet', 7.0, 2.0, '2026-12-22'),
('D083', 'HS033', 'PC13', 'Thi hoc ky', 8.5, 3.0, '2026-12-23'),
('D084', 'HS034', 'PC14', '15 phut', 9.0, 1.0, '2026-12-24'),
('D085', 'HS035', 'PC15', '1 tiet', 6.5, 2.0, '2026-12-25'),
('D086', 'HS036', 'PC16', 'Thi hoc ky', 7.5, 3.0, '2026-12-26'),
('D087', 'HS037', 'PC17', '15 phut', 8.5, 1.0, '2026-12-27'),
('D088', 'HS038', 'PC18', '1 tiet', 8.0, 2.0, '2026-12-28'),
('D089', 'HS039', 'PC19', 'Thi hoc ky', 9.0, 3.0, '2026-12-29'),
('D090', 'HS040', 'PC20', '15 phut', 7.5, 1.0, '2026-12-30'),
('D091', 'HS041', 'PC21', '1 tiet', 8.5, 2.0, '2026-12-31'),
('D092', 'HS042', 'PC22', 'Thi hoc ky', 7.0, 3.0, '2027-01-02'),
('D093', 'HS043', 'PC23', '15 phut', 8.0, 1.0, '2027-01-03'),
('D094', 'HS044', 'PC24', '1 tiet', 9.0, 2.0, '2027-01-04'),
('D095', 'HS045', 'PC25', 'Thi hoc ky', 6.5, 3.0, '2027-01-05'),
('D096', 'HS046', 'PC26', '15 phut', 7.5, 1.0, '2027-01-06'),
('D097', 'HS047', 'PC27', '1 tiet', 8.5, 2.0, '2027-01-07'),
('D098', 'HS048', 'PC28', 'Thi hoc ky', 8.0, 3.0, '2027-01-08'),
('D099', 'HS049', 'PC29', '15 phut', 9.5, 1.0, '2027-01-09'),
('D100', 'HS050', 'PC30', '1 tiet', 7.5, 2.0, '2027-01-10');