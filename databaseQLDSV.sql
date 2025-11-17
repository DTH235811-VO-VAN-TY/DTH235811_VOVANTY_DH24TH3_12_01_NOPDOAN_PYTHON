-- -----------------------------------------------------------------
-- TỆP SQL TỔNG HỢP - TẠO MỚI TOÀN BỘ DATABASE QLDSV
-- -----------------------------------------------------------------
-- (Bao gồm sửa lỗi Collation, gộp khoa, thêm Admin, SV/GV/Môn Sư phạm)

-- BƯỚC 1: TẠO DATABASE VÀ CHỌN
CREATE DATABASE IF NOT EXISTS qldsv_db
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE qldsv_db;
SET NAMES 'utf8mb4';

-- ---------------------------------
-- BƯỚC 2: TẠO BẢNG 'khoa'
-- ---------------------------------
CREATE TABLE khoa (
    MaKhoa VARCHAR(10) PRIMARY KEY,
    TenKhoa VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------
-- BƯỚC 3: TẠO BẢNG 'students'
-- ---------------------------------
CREATE TABLE students (
    MaSV VARCHAR(20) PRIMARY KEY,
    HoTen VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
    GioiTinh VARCHAR(10),
    NgaySinh DATE,
    DiaChi VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    Lop VARCHAR(50),
    MaKhoa VARCHAR(10) NULL,
    
    FOREIGN KEY (MaKhoa) REFERENCES khoa(MaKhoa)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------
-- BƯỚC 4: TẠO BẢNG 'monhoc'
-- ---------------------------------
CREATE TABLE monhoc (
    MaMon VARCHAR(10) PRIMARY KEY,
    TenMon VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
    SoTinChi INT,
    HocKy INT,
    MaKhoa VARCHAR(10) NULL,
    
    FOREIGN KEY (MaKhoa) REFERENCES khoa(MaKhoa)
        ON DELETE CASCADE ON UPDATE CASCADE -- Nếu xóa khoa -> xóa môn
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
-- (Lưu ý: Collation của MaMon đã được đặt là utf8mb4_unicode_ci)

-- ---------------------------------
-- BƯỚC 5: TẠO BẢNG 'diem'
-- ---------------------------------
CREATE TABLE diem (
    DiemID INT AUTO_INCREMENT PRIMARY KEY,
    MaSV VARCHAR(20) NOT NULL,
    MaMon VARCHAR(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
    DiemQuaTrinh FLOAT,
    DiemThi FLOAT,
    
    FOREIGN KEY (MaSV) REFERENCES students(MaSV)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Xóa sinh viên -> xóa điểm
    FOREIGN KEY (MaMon) REFERENCES monhoc(MaMon)
        ON DELETE CASCADE ON UPDATE CASCADE, -- Xóa môn học -> xóa điểm
        
    UNIQUE KEY uk_diem_sv_mon (MaSV, MaMon) -- Mỗi SV chỉ có 1 điểm cho 1 môn
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------
-- BƯỚC 6: TẠO BẢNG 'taikhoan'
-- ---------------------------------
CREATE TABLE taikhoan (
    Username VARCHAR(50) PRIMARY KEY,
    Password VARCHAR(255) NOT NULL,
    Role VARCHAR(20) NOT NULL, -- 'Admin', 'Teacher', 'Student'
    MaKhoa VARCHAR(10) NULL,
    
    FOREIGN KEY (MaKhoa) REFERENCES khoa(MaKhoa)
        ON DELETE SET NULL ON UPDATE CASCADE,
    -- Liên kết Username (nếu là SV) với MaSV
    FOREIGN KEY (Username) REFERENCES students(MaSV)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------
-- BƯỚC 7: TẠO BẢNG 'dieu_kien'
-- ---------------------------------
CREATE TABLE dieu_kien (
    DKID INT AUTO_INCREMENT PRIMARY KEY,
    MaMon VARCHAR(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
    MaMon_TienQuyet VARCHAR(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
    
    CONSTRAINT fk_dieu_kien_monhoc FOREIGN KEY (MaMon) 
        REFERENCES monhoc(MaMon) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_dieu_kien_monhoc_tienquyet FOREIGN KEY (MaMon_TienQuyet) 
        REFERENCES monhoc(MaMon) ON DELETE CASCADE ON UPDATE CASCADE,
    
    UNIQUE KEY uk_dieu_kien (MaMon, MaMon_TienQuyet)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------
-- BƯỚC 8: CHÈN DỮ LIỆU MẪU
-- ---------------------------------

-- 1. Chèn Khoa
INSERT INTO khoa (MaKhoa, TenKhoa) VALUES
('CNTT', 'Công nghệ Thông tin'),
('KITE', 'Khoa Kinh tế'),
('LU', 'Khoa Luật'),
('SP', 'Sư phạm (Sư phạm Toán)');

-- 2. Chèn Sinh viên
INSERT INTO students (MaSV, HoTen, NgaySinh, GioiTinh, DiaChi, Lop, MaKhoa) VALUES
-- CNTT
('2025001', 'Nguyễn Văn An', '2004-05-15', 'Nam', 'Long Xuyên, An Giang', '25CNTT', 'CNTT'),
('2025004', 'Phạm Mỹ Dung', '2005-09-10', 'Nữ', 'Kiên Giang', '25CNTT', 'CNTT'),
('2025007', 'Hoàng Văn Hải', '2004-03-12', 'Nam', 'Sóc Trăng', '25CNTT', 'CNTT'),
('2025010', 'Lý Thị Lan', '2005-04-18', 'Nữ', 'Bạc Liêu', '25CNTT', 'CNTT'),
('2025013', 'Đặng Quốc Phong', '2004-02-14', 'Nam', 'Cần Thơ', '25CNTT', 'CNTT'),
('2025016', 'Trương Ngọc Thảo', '2005-03-08', 'Nữ', 'Long Xuyên, An Giang', '25CNTT', 'CNTT'),
('2025019', 'Ngô Thanh Việt', '2004-01-09', 'Nam', 'Bạc Liêu', '25CNTT', 'CNTT'),
('2025022', 'Kiều Thị Diễm', '2005-12-03', 'Nữ', 'An Giang', '25CNTT', 'CNTT'),
('2025025', 'Lê Đức Nam', '2004-09-15', 'Nam', 'Đồng Tháp', '25CNTT', 'CNTT'),
('2025028', 'Võ Thị Trinh', '2005-08-16', 'Nữ', 'Vĩnh Long', '25CNTT', 'CNTT'),
('2025031', 'Huỳnh Minh Nhật', '2004-08-10', 'Nam', 'Tiền Giang', '25CNTT', 'CNTT'),
('2025035', 'Nguyễn Tấn Phát', '2004-06-30', 'Nam', 'Long An', '25CNTT', 'CNTT'),
('2025039', 'Lý Hoàng Nam', '2004-03-03', 'Nam', 'Bà Rịa - Vũng Tàu', '25CNTT', 'CNTT'),
('2025061', 'Trần Trung Hiếu', '2004-05-04', 'Nam', 'An Giang', '24CNTT', 'CNTT'),
('2025062', 'Nguyễn Thúc Thùy Tiên', '2004-05-05', 'Nữ', 'An Giang', '24CNTT', 'CNTT'),

-- KITE (Gộp QTKD và MK)
('2025002', 'Trần Thị Bình', '2005-02-20', 'Nữ', 'Châu Đốc, An Giang', '25KITE1', 'KITE'),
('2025005', 'Võ Minh Đức', '2004-07-25', 'Nam', 'Long Xuyên, An Giang', '25KITE2', 'KITE'),
('2025006', 'Đỗ Thị Giang', '2005-01-30', 'Nữ', 'Đồng Tháp', '25KITE1', 'KITE'),
('2025009', 'Trần Đình Khang', '2004-12-28', 'Nam', 'Long Xuyên, An Giang', '25KITE2', 'KITE'),
('2025011', 'Phan Văn Mạnh', '2004-10-03', 'Nam', 'Cà Mau', '25KITE1', 'KITE'),
('2025014', 'Bùi Thị Quyên', '2005-11-19', 'Nữ', 'Kiên Giang', '25KITE2', 'KITE'),
('2025015', 'Mai Văn Sang', '2004-08-29', 'Nam', 'Đồng Tháp', '25KITE1', 'KITE'),
('2025018', 'Vương Thị Uyên', '2005-07-14', 'Nữ', 'Vĩnh Long', '25KITE2', 'KITE'),
('2025020', 'Châu Mỹ Xuân', '2005-10-25', 'Nữ', 'Long Xuyên, An Giang', '25KITE1', 'KITE'),
('2025023', 'Tô Minh Hiếu', '2004-04-07', 'Nam', 'Cần Thơ', '25KITE2', 'KITE'),
('2025024', 'Nguyễn Phương Mai', '2005-05-31', 'Nữ', 'Kiên Giang', '25KITE1', 'KITE'),
('2025027', 'Phạm Công Thành', '2004-07-01', 'Nam', 'Sóc Trăng', '25KITE2', 'KITE'),
('2025029', 'Hoàng Ngọc Tuấn', '2004-11-23', 'Nam', 'Bạc Liêu', '25KITE1', 'KITE'),
('2025032', 'Ngô Thị Kim Anh', '2005-03-25', 'Nữ', 'Bến Tre', '25KITE2', 'KITE'),
('2025033', 'Trịnh Văn Sơn', '2004-12-15', 'Nam', 'Trà Vinh', '25KITE1', 'KITE'),
('2025036', 'Đỗ Mai Hương', '2005-09-02', 'Nữ', 'Đồng Nai', '25KITE2', 'KITE'),
('2025037', 'Vũ Đình Phong', '2004-10-18', 'Nam', 'Bình Dương', '25KITE1', 'KITE'),
('2025040', 'Trần Khánh Linh', '2005-07-20', 'Nữ', 'Bình Phước', '25KITE2', 'KITE'),

-- LU
('2025003', 'Lê Hoàng Cường', '2004-11-01', 'Nam', 'Cần Thơ', '25LU', 'LU'),
('2025008', 'Nguyễn Ngọc Hân', '2005-08-05', 'Nữ', 'Vĩnh Long', '25LU', 'LU'),
('2025012', 'Huỳnh Kiều Nga', '2005-06-22', 'Nữ', 'An Giang', '25LU', 'LU'),
('2025017', 'Lâm Minh Tiến', '2004-09-21', 'Nam', 'Sóc Trăng', '25LU', 'LU'),
('2025021', 'Dương Văn Bình', '2004-06-11', 'Nam', 'Cà Mau', '25LU', 'LU'),
('2025026', 'Trần Thúy Quỳnh', '2005-01-22', 'Nữ', 'Long Xuyên, An Giang', '25LU', 'LU'),
('2025030', 'Đặng Kim Yến', '2005-02-09', 'Nữ', 'Cà Mau', '25LU', 'LU'),
('2025034', 'Lê Thảo Vy', '2005-01-05', 'Nữ', 'Hậu Giang', '25LU', 'LU'),
('2025038', 'Phan Ngọc Diệp', '2005-04-29', 'Nữ', 'Tây Ninh', '25LU', 'LU'),

-- SP
('2025041', 'Trần Văn Hoàng', '2004-01-15', 'Nam', 'An Giang', '25SPTOAN', 'SP'),
('2025042', 'Nguyễn Thị Lan Anh', '2005-02-18', 'Nữ', 'Đồng Tháp', '25SPTOAN', 'SP'),
('2025043', 'Lê Minh Khôi', '2004-11-30', 'Nam', 'Cần Thơ', '25SPTOAN', 'SP'),
('2025044', 'Phạm Thị Thu Thảo', '2005-09-12', 'Nữ', 'Kiên Giang', '25SPTOAN', 'SP'),
('2025045', 'Võ Thanh Tùng', '2004-07-28', 'Nam', 'Long Xuyên, An Giang', '25SPTOAN', 'SP'),
('2025046', 'Đỗ Ngọc Diệp', '2005-01-25', 'Nữ', 'Vĩnh Long', '25SPTOAN', 'SP'),
('2025047', 'Huỳnh Hữu Nghĩa', '2004-03-19', 'Nam', 'Sóc Trăng', '25SPTOAN', 'SP'),
('2025048', 'Nguyễn Kim Ngân', '2005-08-08', 'Nữ', 'Bạc Liêu', '25SPTOAN', 'SP'),
('2025049', 'Trần Đình Trọng', '2004-12-01', 'Nam', 'Cà Mau', '25SPTOAN', 'SP'),
('2025050', 'Lý Ngọc Hân', '2005-04-15', 'Nữ', 'Trà Vinh', '25SPTOAN', 'SP');

-- 3. Chèn Môn học
INSERT INTO monhoc (MaMon, TenMon, SoTinChi, HocKy, MaKhoa) VALUES
-- CNTT
('IT101', 'Lập trình C căn bản', 3, 1, 'CNTT'),
('IT102', 'Cấu trúc dữ liệu và giải thuật', 4, 1, 'CNTT'),
('IT103', 'Cơ sở dữ liệu', 4, 1, 'CNTT'),
('IT303', 'Trí tuệ nhân tạo', 3, 1, 'CNTT'),
('IT304', 'Chuyên đề Python', 2, 1, 'CNTT'),
('IT201', 'Lập trình hướng đối tượng (Java)', 3, 2, 'CNTT'),
('IT202', 'Công nghệ phần mềm', 3, 2, 'CNTT'),
('IT203', 'Lập trình Web (PHP & MySQL)', 3, 2, 'CNTT'),
('IT301', 'An toàn và bảo mật thông tin', 3, 2, 'CNTT'),
('IT302', 'Mạng máy tính', 3, 2, 'CNTT'),
-- KITE (Gộp QTKD + MK)
('BA101', 'Kinh tế vi mô', 3, 1, 'KITE'),
('BA102', 'Quản trị học', 3, 1, 'KITE'),
('BA103', 'Nguyên lý kế toán', 3, 1, 'KITE'),
('BA201', 'Marketing căn bản', 3, 1, 'KITE'),
('BA304', 'Kỹ năng lãnh đạo', 2, 1, 'KITE'),
('BA202', 'Quản trị nhân sự', 3, 2, 'KITE'),
('BA203', 'Quản trị tài chính', 3, 2, 'KITE'),
('BA301', 'Kinh doanh quốc tế', 3, 2, 'KITE'),
('BA302', 'Luật kinh doanh', 3, 2, 'KITE'),
('BA303', 'Quản trị dự án', 2, 2, 'KITE'),
('MK102', 'Nghiên cứu Marketing', 3, 3, 'KITE'),
('MK103', 'Hành vi người tiêu dùng', 3, 3, 'KITE'),
('MK104', 'Quản trị Marketing', 3, 3, 'KITE'),
('MK201', 'Marketing dịch vụ', 3, 3, 'KITE'),
('MK304', 'Quan hệ công chúng (PR)', 2, 3, 'KITE'),
('MK202', 'Quản trị thương hiệu', 3, 4, 'KITE'),
('MK203', 'Truyền thông Marketing tích hợp (IMC)', 3, 4, 'KITE'),
('MK303', 'Marketing quốc tế', 2, 4, 'KITE'),
('MK301', 'Digital Marketing', 3, 4, 'KITE'),
('MK302', 'Quản trị kênh phân phối', 3, 4, 'KITE'),
-- LU
('LW101', 'Lý luận nhà nước và pháp luật', 3, 1, 'LU'),
('LW102', 'Luật Hiến pháp', 3, 1, 'LU'),
('LW103', 'Luật Hành chính', 3, 1, 'LU'),
('LW303', 'Luật Tố tụng Hình sự', 3, 1, 'LU'),
('LW304', 'Luật Sở hữu trí tuệ', 2, 1, 'LU'),
('LW201', 'Luật Dân sự 1 (Đại cương)', 4, 2, 'LU'),
('LW202', 'Luật Hình sự 1 (Đại cương)', 4, 2, 'LU'),
('LW203', 'Luật Lao động', 3, 2, 'LU'),
('LW301', 'Tố tụng Dân sự', 3, 2, 'LU'),
('LW302', 'Luật Thương mại', 3, 2, 'LU'),
-- SP
('SPM101', 'Giải tích 1', 4, 1, 'SP'),
('SPM102', 'Đại số tuyến tính', 4, 1, 'SP'),
('SPM103', 'Hình học giải tích', 3, 1, 'SP'),
('SPM104', 'Những nguyên lý CB của CN Mác-Lênin 1', 2, 1, 'SP'),
('SPM105', 'Tâm lý học đại cương', 2, 1, 'SP'),
('SPM106', 'Giải tích 2', 4, 2, 'SP'),
('SPM107', 'Đại số đại cương', 3, 2, 'SP'),
('SPM108', 'Phương pháp dạy học Toán 1', 2, 2, 'SP'),
('SPM109', 'Giáo dục học đại cương', 2, 2, 'SP'),
('SPM110', 'Những nguyên lý CB của CN Mác-Lênin 2', 3, 2, 'SP');

-- 4. Chèn Tài khoản
-- (Lệnh này phải chạy SAU khi chèn Sinh viên vì có khóa ngoại)
INSERT INTO taikhoan (Username, Password, Role, MaKhoa) VALUES
-- Admin
('admin', 'admin123', 'Admin', NULL),
-- Giáo viên
('gv_cntt', '123', 'Teacher', 'CNTT'),
('gv_kite', '123', 'Teacher', 'KITE'),
('gv_lu', '123', 'Teacher', 'LU'),
('gv_sp', '123', 'Teacher', 'SP'),
-- Sinh viên (Mật khẩu là 3 số cuối MaSV)
('2025001', '001', 'Student', 'CNTT'),
('2025002', '002', 'Student', 'KITE'),
('2025003', '003', 'Student', 'LU'),
('2025004', '004', 'Student', 'CNTT'),
('2025005', '005', 'Student', 'KITE'),
('2025006', '006', 'Student', 'KITE'),
('2025007', '007', 'Student', 'CNTT'),
('2025008', '008', 'Student', 'LU'),
('2025009', '009', 'Student', 'KITE'),
('2025010', '010', 'Student', 'CNTT'),
('2025011', '011', 'Student', 'KITE'),
('2025012', '012', 'Student', 'LU'),
('2025013', '013', 'Student', 'CNTT'),
('2025014', '014', 'Student', 'KITE'),
('2025015', '015', 'Student', 'KITE'),
('2025016', '016', 'Student', 'CNTT'),
('2025017', '017', 'Student', 'LU'),
('2025018', '018', 'Student', 'KITE'),
('2025019', '019', 'Student', 'CNTT'),
('2025020', '020', 'Student', 'KITE'),
('2025021', '021', 'Student', 'LU'),
('2025022', '022', 'Student', 'CNTT'),
('2025023', '023', 'Student', 'KITE'),
('2025024', '024', 'Student', 'KITE'),
('2025025', '025', 'Student', 'CNTT'),
('2025026', '026', 'Student', 'LU'),
('2025027', '027', 'Student', 'KITE'),
('2025028', '028', 'Student', 'CNTT'),
('2025029', '029', 'Student', 'KITE'),
('2025030', '030', 'Student', 'LU'),
('2025031', '031', 'Student', 'CNTT'),
('2025032', '032', 'Student', 'KITE'),
('2025033', '033', 'Student', 'KITE'),
('2025034', '034', 'Student', 'LU'),
('2025035', '035', 'Student', 'CNTT'),
('2025036', '036', 'Student', 'KITE'),
('2025037', '037', 'Student', 'KITE'),
('2025038', '038', 'Student', 'LU'),
('2025039', '039', 'Student', 'CNTT'),
('2025040', '040', 'Student', 'KITE'),
('2025041', '041', 'Student', 'SP'),
('2025042', '042', 'Student', 'SP'),
('2025043', '043', 'Student', 'SP'),
('2025044', '044', 'Student', 'SP'),
('2025045', '045', 'Student', 'SP'),
('2025046', '046', 'Student', 'SP'),
('2025047', '047', 'Student', 'SP'),
('2025048', '048', 'Student', 'SP'),
('2025049', '049', 'Student', 'SP'),
('2025050', '050', 'Student', 'SP'),
('2025061', '061', 'Student', 'CNTT'),
('2025062', '062', 'Student', 'CNTT');

-- 5. Chèn dữ liệu Môn tiên quyết
INSERT INTO dieu_kien (MaMon, MaMon_TienQuyet) VALUES
('IT102', 'IT101'), -- Cấu trúc DLGT cần Lập trình C
('IT201', 'IT102'), -- Lập trình HĐT cần Cấu trúc DLGT
('IT203', 'IT101'), -- Lập trình Web cần Lập trình C
('SPM106', 'SPM101'), -- Giải tích 2 cần Giải tích 1
('SPM107', 'SPM102'),  -- Đại số đại cương cần Đại số tuyến tính
('BA201', 'BA102'), -- Marketing căn bản cần Kinh tế vi mô (Ví dụ)
('BA203', 'BA103'); -- Tài chính DN cần Nguyên lý Kế toán (Ví dụ)

-- 6. Chèn dữ liệu Điểm mẫu (Ví dụ)
INSERT INTO diem (MaSV, MaMon, DiemQuaTrinh, DiemThi) VALUES
-- SV 2025001 (CNTT)
('2025001', 'IT101', 8.0, 7.5),
('2025001', 'IT102', 7.0, 8.0),
-- SV 2025006 (KITE)
('2025006', 'BA101', 7.0, 8.0),
('2025006', 'BA102', 10.0, 7.0),
('2025006', 'BA103', 10.0, 8.0),
('2025006', 'BA201', 8.0, 8.0),
('2025006', 'BA304', 5.0, 5.0),
('2025006', 'BA202', 7.0, 8.0), -- Kỳ 2
('2025006', 'BA203', 8.0, 9.0), -- Kỳ 2
('2025006', 'BA301', 10.0, 10.0), -- Kỳ 2
('2025006', 'BA302', 5.0, 9.0), -- Kỳ 2
('2025006', 'BA303', 10.0, 7.0), -- Kỳ 2
-- SV 2025041 (SP)
('2025041', 'SPM101', 9.0, 9.5),
('2025041', 'SPM102', 8.0, 8.5),
('2025041', 'SPM103', 7.0, 7.0),
('2025041', 'SPM104', 9.0, 8.0),
('2025041', 'SPM105', 8.0, 9.0),
('2025041', 'SPM106', 4.0, 5.0); -- Đã học 1 môn kỳ 2