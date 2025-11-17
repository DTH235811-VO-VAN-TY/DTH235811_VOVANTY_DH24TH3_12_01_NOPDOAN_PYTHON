import mysql.connector
from tkinter import messagebox
import datetime
import re

class StudentManager:
    """
    Xử lý logic nghiệp vụ liên quan đến sinh viên, khoa, môn học, điểm,
    ràng buộc môn tiên quyết, thống kê, VÀ QUẢN LÝ TÀI KHOẢN (cho Admin).
    """
    def __init__(self, db_connector):
        self.db_connector = db_connector

    def get_connection(self):
        """Lấy kết nối từ DBConnector."""
        conn = self.db_connector.get_connection()
        if conn is None or not conn.is_connected():
            print("[Manager] Kết nối DB bị mất. Đang thử kết nối lại...")
            conn = self.db_connector.connect()
            if conn is None or not conn.is_connected():
                print("[Manager] Lỗi: Không thể kết nối lại DB.")
                return None
            else:
                 print("[Manager] Kết nối lại DB thành công.")
        return conn

    # --- Hàm lấy thông tin Sinh viên ---
    
    def get_student_details(self, ma_sv):
        """Lấy thông tin chi tiết (bao gồm MaKhoa, TenKhoa) của 1 sinh viên."""
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT s.MaSV, s.HoTen, s.Lop, s.MaKhoa, k.TenKhoa, 
                       DATE_FORMAT(s.NgaySinh, '%d/%m/%Y') AS NgaySinh, s.GioiTinh
                FROM students s
                LEFT JOIN khoa k ON s.MaKhoa = k.MaKhoa
                WHERE TRIM(s.MaSV) = %s
            """
            cursor.execute(query, (ma_sv,))
            student_info = cursor.fetchone()
            return student_info
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi khi lấy chi tiết sinh viên: {err}")
            messagebox.showerror("Lỗi DB", f"Lỗi khi lấy chi tiết sinh viên: {err}")
            return None
        finally:
            cursor.close()

    def get_all_students_info_by_khoa(self, ma_khoa, search_by=None, keyword=None):
        """
        Lấy thông tin sinh viên, lọc theo KHOA (nếu MaKhoa được cung cấp)
        và có thể lọc theo tìm kiếm.
        """
        print(f"[Manager] Lọc SV: Khoa={ma_khoa}, Tiêu chí={search_by}, Keyword={keyword}")
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        students_list = []
        try:
            base_query = """
                SELECT s.MaSV, s.HoTen, s.GioiTinh, DATE_FORMAT(s.NgaySinh, '%d/%m/%Y') AS NgaySinh, s.DiaChi, s.Lop, k.TenKhoa
                FROM students s
                LEFT JOIN khoa k ON s.MaKhoa = k.MaKhoa
            """
            params = []
            conditions = []

            # 1. Lọc theo Khoa (nếu MaKhoa không phải None hoặc 'ALL')
            if ma_khoa:
                conditions.append("s.MaKhoa = %s")
                params.append(ma_khoa)

            # 2. Lọc theo từ khóa tìm kiếm
            if search_by and keyword:
                allowed_columns = {"Mã SV": "s.MaSV", "Họ và tên": "s.HoTen", "Lớp": "s.Lop", "Địa chỉ": "s.DiaChi"}
                db_column = allowed_columns.get(search_by)
                
                if db_column:
                    if db_column == "s.MaSV":
                        conditions.append(f"TRIM({db_column}) = %s")
                        params.append(keyword)
                    else:
                        conditions.append(f"{db_column} LIKE %s")
                        params.append(f"%{keyword}%")
                else:
                     print(f"[Manager] Cảnh báo: Cột tìm kiếm không hợp lệ '{search_by}'")

            if conditions:
                query = base_query + " WHERE " + " AND ".join(conditions)
            else:
                query = base_query # Admin xem tất cả khoa

            query += " ORDER BY s.MaKhoa, s.MaSV" # Sắp xếp theo khoa trước
            
            print(f"[Manager] Query get students: {query}, Params: {params}")
            cursor.execute(query, params if params else None)
            students_list = cursor.fetchall()
            print(f"[Manager] Tìm kiếm: Kết quả={len(students_list)}")
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi khi lấy danh sách sinh viên: {err}")
            messagebox.showerror("Lỗi DB", f"Lỗi khi tải danh sách sinh viên: {err}")
        finally:
            cursor.close()
        return students_list

    # --- Các hàm Thêm/Sửa/Xóa Sinh viên ---
    def add_student(self, data):
        """Thêm sinh viên mới vào bảng students."""
        print(f"[Manager] Gọi add_student với data: {data}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối đến database."
        cursor = conn.cursor()
        ngay_sinh_obj = None
        try:
            if data.get("NgaySinh"): ngay_sinh_obj = datetime.datetime.strptime(data["NgaySinh"], "%d/%m/%Y").date()
        except ValueError:
            print("[Manager] Lỗi add_student: Ngày sinh không hợp lệ.")
            return False, "Ngày sinh không hợp lệ. Định dạng là DD/MM/YYYY."
        try:
            cursor.execute("SELECT MaSV FROM students WHERE TRIM(MaSV) = %s", (data["MaSV"].strip(),))
            if cursor.fetchone():
                 print(f"[Manager] Lỗi add_student: Mã SV '{data['MaSV']}' đã tồn tại.")
                 return False, f"Mã sinh viên '{data['MaSV']}' đã tồn tại."
            
            sql = "INSERT INTO students (MaSV, HoTen, NgaySinh, GioiTinh, DiaChi, Lop, MaKhoa) VALUES (%s, %s, %s, %s, %s, %s, %s)"
            val = (data["MaSV"].strip(), data["HoTen"], ngay_sinh_obj, data["GioiTinh"], data.get("DiaChi"), data["Lop"], data["MaKhoa"])
            print(f"[Manager] Query add student: {sql}, Values: {val}")
            cursor.execute(sql, val)
            conn.commit()
            
            try:
                sql_acc = "INSERT INTO taikhoan (Username, Password, Role, MaKhoa) VALUES (%s, %s, 'Student', %s)"
                password = data["MaSV"].strip()[-3:] 
                val_acc = (data["MaSV"].strip(), password, data["MaKhoa"])
                cursor.execute(sql_acc, val_acc)
                conn.commit()
                print(f"[Manager] Đã tự động tạo tài khoản cho SV: {data['MaSV']} với MK: {password}")
            except mysql.connector.Error as acc_err:
                 print(f"[Manager] Lỗi khi tạo tài khoản tự động: {acc_err}")
                 pass 
                 
            print("[Manager] Thêm sinh viên thành công!")
            return True, "Thêm sinh viên và tạo tài khoản thành công!"
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi DB khi thêm sinh viên: {err}")
            conn.rollback(); return False, f"Lỗi khi thêm sinh viên: {err}"
        finally: cursor.close()

    def update_student(self, data):
        """Cập nhật thông tin sinh viên trong bảng students."""
        print(f"[Manager] Gọi update_student với data: {data}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối đến database."
        cursor = conn.cursor()
        ngay_sinh_obj = None
        try:
            if data.get("NgaySinh"): ngay_sinh_obj = datetime.datetime.strptime(data["NgaySinh"], "%d/%m/%Y").date()
        except ValueError:
            print("[Manager] Lỗi update_student: Ngày sinh không hợp lệ.")
            return False, "Ngày sinh không hợp lệ. Định dạng là DD/MM/YYYY."
        try:
            sql = "UPDATE students SET HoTen=%s, NgaySinh=%s, GioiTinh=%s, DiaChi=%s, Lop=%s, MaKhoa=%s WHERE TRIM(MaSV)=%s"
            val = (data["HoTen"], ngay_sinh_obj, data["GioiTinh"], data.get("DiaChi"), data["Lop"], data["MaKhoa"], data["MaSV"])
            print(f"[Manager] Query update student: {sql}, Values: {val}")
            cursor.execute(sql, val)
            conn.commit()
            if cursor.rowcount == 0:
                 print(f"[Manager] Lỗi update_student: Không tìm thấy MaSV '{data['MaSV']}'.")
                 return False, f"Không tìm thấy sinh viên với Mã SV '{data['MaSV']}' để cập nhật."
            print("[Manager] Cập nhật sinh viên thành công!")
            return True, "Cập nhật thông tin sinh viên thành công!"
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi DB khi cập nhật sinh viên: {err}")
            conn.rollback(); return False, f"Lỗi khi cập nhật sinh viên: {err}"
        finally: cursor.close()

    def delete_student(self, ma_sv):
        """Xóa sinh viên khỏi bảng students (điểm và tài khoản sẽ tự xóa do ON DELETE CASCADE)."""
        print(f"[Manager] Gọi delete_student với MaSV: {ma_sv}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối đến database."
        cursor = conn.cursor()
        try:
            sql_del_acc = "DELETE FROM taikhoan WHERE TRIM(Username) = %s AND Role = 'Student'"
            cursor.execute(sql_del_acc, (ma_sv,))
            
            sql = "DELETE FROM students WHERE TRIM(MaSV) = %s"
            print(f"[Manager] Query delete student: {sql}, Value: ({ma_sv},)")
            cursor.execute(sql, (ma_sv,))
            
            if cursor.rowcount == 0:
                 print(f"[Manager] Lỗi delete_student: Không tìm thấy MaSV '{ma_sv}'.")
                 conn.rollback() 
                 return False, f"Không tìm thấy sinh viên với Mã SV '{ma_sv}' để xóa."

            conn.commit()
            print("[Manager] Xóa sinh viên và tài khoản liên quan thành công!")
            return True, "Xóa sinh viên thành công!"
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi DB khi xóa sinh viên: {err}")
            conn.rollback(); return False, f"Lỗi khi xóa sinh viên: {err}"
        finally: cursor.close()

    # --- Hàm lấy Khoa ---
    def get_all_khoas(self):
        """Lấy danh sách tất cả các khoa."""
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        khoas = []
        try:
            query = "SELECT MaKhoa, TenKhoa FROM khoa ORDER BY TenKhoa"
            cursor.execute(query)
            khoas = cursor.fetchall()
        except mysql.connector.Error as err:
             print(f"[Manager] Lỗi DB khi tải danh sách khoa: {err}")
             messagebox.showerror("Lỗi DB", f"Lỗi khi tải danh sách khoa: {err}")
        finally:
            cursor.close()
        print(f"[Manager] Lấy danh sách khoa: {len(khoas)} khoa.")
        return khoas
        
    def get_khoa_info(self, ma_khoa):
        """Lấy thông tin của một khoa."""
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        try:
            query = "SELECT TenKhoa FROM khoa WHERE MaKhoa = %s"
            cursor.execute(query, (ma_khoa,))
            return cursor.fetchone() # Trả về {'TenKhoa': '...'} hoặc None
        except mysql.connector.Error as err:
             print(f"[Manager] Lỗi DB khi lấy thông tin khoa: {err}")
             return None
        finally:
            cursor.close()


    # --- Hàm lấy/sửa Môn học ---
    def get_subjects_by_major_and_semester(self, major_code=None, semester=None):
        """
        Lấy danh sách môn học, lọc theo mã ngành và/hoặc học kỳ.
        Nếu major_code là None, lấy tất cả.
        """
        print(f"[Manager] Gọi get_subjects_by_major_and_semester: major={major_code}, semester={semester}")
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        subjects = []
        try:
            query = "SELECT TRIM(MaMon) AS MaMon, TenMon, SoTinChi, HocKy, MaKhoa FROM monhoc"
            conditions = []
            params = []
            if major_code: # Nếu có mã ngành
                conditions.append("MaKhoa = %s")
                params.append(major_code)
            if semester is not None: # Nếu có học kỳ
                conditions.append("HocKy = %s")
                params.append(semester)
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            query += " ORDER BY MaKhoa, HocKy, MaMon" # Sắp xếp theo Khoa trước
            print(f"[Manager] Query get subjects: {query}, Params: {params}")
            cursor.execute(query, params if params else None)
            subjects = cursor.fetchall()
        except mysql.connector.Error as err:
             print(f"[Manager] Lỗi DB khi tải môn học: {err}")
             messagebox.showerror("Lỗi DB", f"Lỗi khi tải danh sách môn học: {err}")
        finally:
            cursor.close()
        print(f"[Manager] Lấy môn học: {len(subjects)} môn.")
        return subjects

    def add_subject(self, data):
        """Thêm môn học mới vào bảng monhoc."""
        print(f"[Manager] Gọi add_subject với data: {data}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối."
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT MaMon FROM monhoc WHERE TRIM(MaMon) = %s", (data["MaMon"],))
            if cursor.fetchone():
                 return False, f"Mã môn '{data['MaMon']}' đã tồn tại."
            
            sql = "INSERT INTO monhoc (MaMon, TenMon, SoTinChi, HocKy, MaKhoa) VALUES (%s, %s, %s, %s, %s)"
            val = (data["MaMon"].strip(), data["TenMon"], data["SoTinChi"], data["HocKy"], data["MaKhoa"])
            cursor.execute(sql, val)
            conn.commit()
            return True, "Thêm môn học thành công!"
        except mysql.connector.Error as err:
            conn.rollback()
            return False, f"Lỗi khi thêm môn học: {err}"
        finally:
            cursor.close()

    def update_subject(self, data):
        """Cập nhật thông tin môn học."""
        print(f"[Manager] Gọi update_subject với data: {data}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối."
        cursor = conn.cursor()
        try:
            # Sửa: Cho phép sửa MaKhoa khi update
            sql = "UPDATE monhoc SET TenMon = %s, SoTinChi = %s, HocKy = %s, MaKhoa = %s WHERE TRIM(MaMon) = %s"
            val = (data["TenMon"], data["SoTinChi"], data["HocKy"], data["MaKhoa"], data["MaMon"])
            cursor.execute(sql, val)
            conn.commit()
            if cursor.rowcount == 0:
                return False, f"Không tìm thấy môn học '{data['MaMon']}' để cập nhật."
            return True, "Cập nhật môn học thành công!"
        except mysql.connector.Error as err:
            conn.rollback()
            return False, f"Lỗi khi cập nhật môn học: {err}"
        finally:
            cursor.close()
            
    def delete_subject(self, ma_mon):
        """Xóa môn học (điểm và điều kiện liên quan sẽ tự xóa do ON DELETE CASCADE)."""
        print(f"[Manager] Gọi delete_subject với MaMon: {ma_mon}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối."
        cursor = conn.cursor()
        try:
            sql = "DELETE FROM monhoc WHERE TRIM(MaMon) = %s"
            cursor.execute(sql, (ma_mon,))
            conn.commit()
            if cursor.rowcount == 0:
                 return False, f"Không tìm thấy môn học '{ma_mon}' để xóa."
            return True, "Xóa môn học thành công!"
        except mysql.connector.Error as err:
            conn.rollback()
            return False, f"Lỗi khi xóa môn học: {err}"
        finally:
            cursor.close()

    # --- Hàm lấy/sửa Điểm ---
    def get_student_grades(self, ma_sv, semester=None):
        """
        Lấy danh sách điểm chi tiết của một sinh viên, có thể lọc theo học kỳ.
        Sử dụng TRIM() để đảm bảo tính nhất quán.
        """
        print(f"[Manager] Gọi get_student_grades: MaSV={ma_sv}, semester={semester}")
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        grades = []
        try:
            sql = """
                SELECT TRIM(d.MaMon) AS MaMon, m.TenMon, m.SoTinChi, m.HocKy, d.DiemQuaTrinh, d.DiemThi
                FROM diem d JOIN monhoc m ON TRIM(d.MaMon) = TRIM(m.MaMon)
                WHERE TRIM(d.MaSV) = %s
            """
            params = [ma_sv]
            if semester is not None:
                sql += " AND m.HocKy = %s"
                params.append(semester)
            sql += " ORDER BY m.HocKy, m.MaMon"
            print(f"[Manager] Query get grades: {sql}, Params: {params}")
            cursor.execute(sql, params)
            grades = cursor.fetchall()
            print(f"[Manager] Lấy điểm: {len(grades)} bản ghi.")
        except mysql.connector.Error as err:
            messagebox.showerror("Lỗi DB", f"Lỗi khi tải điểm của sinh viên {ma_sv}: {err}")
            print(f"[Manager] Lỗi DB khi tải điểm của sinh viên {ma_sv}: {err}")
        finally:
            cursor.close()
        return grades
        
    def get_full_grade_report(self, ma_sv, ma_khoa):
        """
        Lấy toàn bộ môn học của khoa (ma_khoa) và ghép điểm của sinh viên (ma_sv).
        """
        print(f"[Manager] Gọi get_full_grade_report: MaSV={ma_sv}, MaKhoa={ma_khoa}")
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        report = []
        try:
            sql = """
                SELECT 
                    TRIM(m.MaMon) AS MaMon, m.TenMon, m.SoTinChi, m.HocKy, 
                    d.DiemQuaTrinh, d.DiemThi
                FROM monhoc m
                LEFT JOIN diem d ON TRIM(m.MaMon) = TRIM(d.MaMon) AND TRIM(d.MaSV) = %s
                WHERE m.MaKhoa = %s
                ORDER BY m.HocKy, m.MaMon;
            """
            params = (ma_sv, ma_khoa)
            print(f"[Manager] Query get full report: {sql}, Params: {params}")
            cursor.execute(sql, params)
            report = cursor.fetchall()
            print(f"[Manager] Lấy báo cáo điểm: {len(report)} bản ghi.")
        except mysql.connector.Error as err:
            messagebox.showerror("Lỗi DB", f"Lỗi khi tải báo cáo điểm: {err}")
            print(f"[Manager] Lỗi DB khi tải báo cáo điểm: {err}")
        finally:
            cursor.close()
        return report

    def calculate_student_gpa(self, ma_sv, diem_dat_he4=1.0): # Ngưỡng ĐẠT là 1.0 (Điểm D)
        """
        Tính điểm trung bình tích lũy (Hệ 10 và Hệ 4) và Tổng số tín chỉ ĐẠT
        cho toàn bộ các môn sinh viên đã học.
        """
        print(f"[Manager] Gọi calculate_student_gpa: MaSV={ma_sv}")
        all_grades_data = self.get_student_grades(ma_sv, semester=None)
        
        total_credits_learned = 0 # Tổng TC các môn đã học (có điểm)
        total_credits_passed = 0  # Tổng TC các môn ĐẠT (>= diem_dat)
        weighted_sum_10 = 0.0
        weighted_sum_4 = 0.0

        if not all_grades_data:
            return None, None, 0, 0 # GPA10, GPA4, TC Đã học, TC Đạt

        for row in all_grades_data:
            diem_qt = row.get("DiemQuaTrinh")
            diem_thi = row.get("DiemThi")
            so_tc = row.get("SoTinChi")
            
            if so_tc is None: continue
            try: so_tc_int = int(so_tc)
            except (ValueError, TypeError): continue

            diem_tk10, diem_tk4, diem_chu = self.calculate_final_grade(diem_qt, diem_thi)

            if diem_tk4 is not None: # Chỉ tính vào GPA nếu môn đó có điểm hợp lệ
                total_credits_learned += so_tc_int
                if diem_tk10 is not None:
                    weighted_sum_10 += diem_tk10 * so_tc_int
                weighted_sum_4 += diem_tk4 * so_tc_int
                
                if diem_tk4 >= diem_dat_he4: # diem_dat_he4 = 1.0 (tương đương 4.0 hệ 10)
                    total_credits_passed += so_tc_int

        gpa_10 = round(weighted_sum_10 / total_credits_learned, 2) if total_credits_learned > 0 else None
        gpa_4 = round(weighted_sum_4 / total_credits_learned, 2) if total_credits_learned > 0 else None

        print(f"[Manager] Kết quả GPA: GPA10={gpa_10}, GPA4={gpa_4}, TC Đã học={total_credits_learned}, TC Đạt={total_credits_passed}")
        
        return gpa_10, gpa_4, total_credits_learned, total_credits_passed


    def add_grade(self, ma_sv, data):
        """Thêm điểm mới cho sinh viên."""
        print(f"[Manager] Gọi add_grade: MaSV={ma_sv}, data={data}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối đến database."
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT MaMon FROM monhoc WHERE TRIM(MaMon) = %s", (data["Mã môn"],))
            if not cursor.fetchone():
                print(f"[Manager] Lỗi add_grade: Mã môn '{data['Mã môn']}' không tồn tại.")
                return False, f"Mã môn '{data['Mã môn']}' không tồn tại trong danh sách môn học."

            sql = "INSERT INTO diem (MaSV, MaMon, DiemQuaTrinh, DiemThi) VALUES (%s, %s, %s, %s)"
            val = (ma_sv.strip(), data["Mã môn"].strip(), data["Điểm quá trình"], data["Điểm thi"])
            print(f"[Manager] Query add grade: {sql}, Values: {val}")
            cursor.execute(sql, val)
            conn.commit()
            print("[Manager] Thêm điểm thành công!")
            return True, "Thêm điểm thành công!"
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi DB khi thêm điểm: {err}")
            conn.rollback()
            if err.errno == 1062:
                sql_check_trim = "SELECT * FROM diem WHERE TRIM(MaSV) = %s AND TRIM(MaMon) = %s"
                cursor.execute(sql_check_trim, (ma_sv, data["Mã môn"]))
                if cursor.fetchone():
                     return False, f"Sinh viên này đã có điểm môn '{data['Mã môn']}'.\nVui lòng chọn Sửa điểm."
                else:
                     return False, f"Lỗi trùng lặp dữ liệu (1062): {err}"
            elif err.errno == 1452:
                 return False, f"Không thể thêm điểm. Mã môn '{data['Mã môn']}' không hợp lệ hoặc không tồn tại."
            return False, f"Lỗi khi thêm điểm: {err}"
        finally:
            cursor.close()

    def update_grade(self, ma_sv, data):
        """Cập nhật điểm đã có của sinh viên."""
        print(f"[Manager] Gọi update_grade: MaSV={ma_sv}, data={data}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối đến database."
        cursor = conn.cursor()
        try:
            sql = "UPDATE diem SET DiemQuaTrinh = %s, DiemThi = %s WHERE TRIM(MaSV) = %s AND TRIM(MaMon) = %s"
            val = (data["Điểm quá trình"], data["Điểm thi"], ma_sv, data["Mã môn"])
            print(f"[Manager] Query update grade: {sql}, Values: {val}")
            cursor.execute(sql, val)
            conn.commit()
            # Bỏ kiểm tra rowcount == 0
            print("[Manager] Cập nhật điểm thành công (hoặc không có gì thay đổi).")
            return True, "Cập nhật điểm thành công!"
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi DB khi cập nhật điểm: {err}")
            conn.rollback()
            return False, f"Lỗi khi cập nhật điểm: {err}"
        finally:
            cursor.close()

    def delete_grade(self, ma_sv, ma_mon):
        """Xóa điểm của một môn học cho sinh viên."""
        print(f"[Manager] Gọi delete_grade: MaSV={ma_sv}, MaMon={ma_mon}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối đến database."
        cursor = conn.cursor()
        try:
            sql = "DELETE FROM diem WHERE TRIM(MaSV) = %s AND TRIM(MaMon) = %s"
            print(f"[Manager] Query delete grade: {sql}, Values: ({ma_sv}, {ma_mon})")
            cursor.execute(sql, (ma_sv, ma_mon))
            conn.commit()
            if cursor.rowcount == 0:
                 print(f"[Manager] Lỗi delete_grade: Không tìm thấy điểm môn '{ma_mon}' của SV '{ma_sv}'.")
                 return False, f"Không tìm thấy điểm của môn '{ma_mon}' cho sinh viên '{ma_sv}' để xóa."
            print("[Manager] Xóa điểm thành công!")
            return True, "Xóa điểm thành công!"
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi DB khi xóa điểm: {err}")
            conn.rollback()
            return False, f"Lỗi khi xóa điểm: {err}"
        finally:
            cursor.close()

    # --- Hàm xử lý Môn Tiên quyết ---
    def get_prerequisites_for_subject(self, ma_mon):
        """Lấy các môn tiên quyết của một môn học."""
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        prereqs = []
        try:
            sql = """
                SELECT dk.MaMon_TienQuyet, m.TenMon
                FROM dieu_kien dk
                JOIN monhoc m ON TRIM(dk.MaMon_TienQuyet) = TRIM(m.MaMon)
                WHERE TRIM(dk.MaMon) = %s
            """
            cursor.execute(sql, (ma_mon,))
            prereqs = cursor.fetchall()
        except mysql.connector.Error as err:
            messagebox.showerror("Lỗi DB", f"Lỗi khi tải môn tiên quyết: {err}")
        finally:
            cursor.close()
        return prereqs

    def add_prerequisite(self, ma_mon, ma_mon_tien_quyet):
        """Thêm một môn tiên quyết."""
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối."
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO dieu_kien (MaMon, MaMon_TienQuyet) VALUES (%s, %s)"
            val = (ma_mon.strip(), ma_mon_tien_quyet.strip())
            cursor.execute(sql, val)
            conn.commit()
            return True, "Thêm môn tiên quyết thành công!"
        except mysql.connector.Error as err:
            conn.rollback()
            if err.errno == 1062: return False, "Môn tiên quyết này đã tồn tại."
            return False, f"Lỗi DB: {err}"
        finally:
            cursor.close()

    def delete_prerequisite(self, ma_mon, ma_mon_tien_quyet):
        """Xóa một môn tiên quyết."""
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối."
        cursor = conn.cursor()
        try:
            sql = "DELETE FROM dieu_kien WHERE TRIM(MaMon) = %s AND TRIM(MaMon_TienQuyet) = %s"
            val = (ma_mon, ma_mon_tien_quyet)
            cursor.execute(sql, val)
            conn.commit()
            if cursor.rowcount == 0:
                return False, "Không tìm thấy điều kiện tiên quyết để xóa."
            return True, "Xóa môn tiên quyết thành công!"
        except mysql.connector.Error as err:
            conn.rollback()
            return False, f"Lỗi DB: {err}"
        finally:
            cursor.close()

    def check_prerequisites(self, ma_sv, ma_mon, diem_dat_he4=1.0):
        """
        Kiểm tra xem sinh viên (ma_sv) đã đạt tất cả môn tiên quyết cho (ma_mon) chưa.
        Đạt nghĩa là có điểm và điểm hệ 4 >= 1.0 (Không phải F).
        """
        print(f"[Manager] Kiểm tra môn tiên quyết cho MaSV={ma_sv}, MaMon={ma_mon}")
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối DB để kiểm tra."
        cursor = conn.cursor(dictionary=True)
        try:
            prereqs = self.get_prerequisites_for_subject(ma_mon)
            if not prereqs:
                print("[Manager] Môn này không có môn tiên quyết.")
                return True, "" # Không có môn tiên quyết, coi như đạt

            print(f"[Manager] Môn tiên quyết yêu cầu: {[p.get('MaMon_TienQuyet') for p in prereqs]}")
            
            all_grades_data = self.get_student_grades(ma_sv, semester=None)
            
            student_grades = {}
            if all_grades_data:
                for grade in all_grades_data:
                    diem_qt = grade.get("DiemQuaTrinh")
                    diem_thi = grade.get("DiemThi")
                    if diem_qt is not None and diem_thi is not None:
                        _, diem_tk4, _ = self.calculate_final_grade(diem_qt, diem_thi)
                        if diem_tk4 is not None:
                            student_grades[grade.get("MaMon")] = diem_tk4 # Lưu điểm hệ 4
            
            print(f"[Manager] Điểm SV đã có (hệ 4): {student_grades}")

            missing_subjects = []
            for prereq in prereqs:
                prereq_code = prereq.get('MaMon_TienQuyet')
                if prereq_code not in student_grades:
                    missing_subjects.append(f"{prereq_code} (Chưa học)")
                elif student_grades[prereq_code] < diem_dat_he4: # Điểm F là 0.0, D là 1.0
                    missing_subjects.append(f"{prereq_code} (Chưa đạt - Điểm F)")

            if missing_subjects:
                print(f"[Manager] Kết quả: Chưa đạt. Thiếu: {missing_subjects}")
                return False, f"Chưa đạt các môn tiên quyết: {', '.join(missing_subjects)}"
            else:
                print("[Manager] Kết quả: Đã đạt tất cả môn tiên quyết.")
                return True, "" # Đã đạt tất cả
        
        except mysql.connector.Error as err:
            return False, f"Lỗi DB khi kiểm tra môn tiên quyết: {err}"
        finally:
            cursor.close()

    # --- HÀM MỚI: Thống kê ---
    def get_khoa_statistics(self, ma_khoa, diem_dat_he4=1.0): # Ngưỡng đạt là 1.0
        """
        Lấy thống kê xếp loại (toàn khóa) cho tất cả sinh viên trong một khoa.
        Nếu ma_khoa là None, thống kê TẤT CẢ các khoa.
        """
        print(f"[Manager] Gọi get_khoa_statistics cho Khoa: {ma_khoa}")
        
        # 1. Lấy danh sách tất cả sinh viên (lọc theo khoa nếu có)
        students_in_khoa = self.get_all_students_info_by_khoa(ma_khoa)
        if not students_in_khoa:
            print("[Manager] Không tìm thấy sinh viên nào trong khoa này.")
            return {}

        stats = {"Xuất sắc": 0, "Giỏi": 0, "Khá": 0, "Trung bình": 0, "Yếu": 0, "Kém": 0, "Chưa xếp loại": 0}
        
        # 2. Lặp qua từng sinh viên
        for student in students_in_khoa:
            ma_sv = student.get('MaSV')
            if not ma_sv:
                continue
            
            # 3. Tính GPA toàn khóa cho sinh viên đó
            gpa_10, gpa_4, total_credits_learned, total_credits_passed = self.calculate_student_gpa(ma_sv, diem_dat_he4)
            
            # 4. Phân loại sinh viên dựa trên GPA hệ 4
            classification = self.classify_gpa_4(gpa_4)
            
            # 5. Đếm
            if classification in stats:
                stats[classification] += 1
            else:
                stats["Chưa xếp loại"] += 1
        
        # 6. Lọc bỏ các mục có 0 sinh viên
        final_stats = {label: count for label, count in stats.items() if count > 0}
        print(f"[Manager] Thống kê cho {ma_khoa}: {final_stats}")
        return final_stats

    # --- Hàm Thống kê Trang chủ (Admin) ---
    def get_overall_statistics(self, diem_dat_he4=1.0):
        """
        Lấy thống kê tổng quan cho Trang chủ (Home).
        Bao gồm: Tổng SV, Tổng Môn, Tổng Khoa, và Top SV mỗi khoa.
        """
        print("[Manager] Gọi get_overall_statistics")
        conn = self.get_connection()
        if not conn: return {}
        cursor = conn.cursor(dictionary=True)
        stats = {}
        try:
            # 1. Tổng số sinh viên
            cursor.execute("SELECT COUNT(*) AS total FROM students")
            stats['total_students'] = cursor.fetchone()['total']
            
            # 2. Tổng số môn học
            cursor.execute("SELECT COUNT(*) AS total FROM monhoc")
            stats['total_subjects'] = cursor.fetchone()['total']
            
            # 3. Tổng số khoa
            cursor.execute("SELECT COUNT(*) AS total FROM khoa")
            stats['total_khoas'] = cursor.fetchone()['total']

            # 4. Top sinh viên mỗi khoa (Dùng Subquery và Window Function - yêu cầu MySQL 8.0+)
            
            # Bước 4a: Tạo VIEW (hoặc Bảng tạm) để tính GPA
            cursor.execute("DROP TEMPORARY TABLE IF EXISTS temp_gpa;")
            cursor.execute("""
                CREATE TEMPORARY TABLE temp_gpa AS
                SELECT 
                    TRIM(d.MaSV) AS MaSV,
                    SUM(CASE 
                        WHEN (d.DiemQuaTrinh * 0.3 + d.DiemThi * 0.7) >= 8.5 THEN 4.0
                        WHEN (d.DiemQuaTrinh * 0.3 + d.DiemThi * 0.7) >= 7.0 THEN 3.0
                        WHEN (d.DiemQuaTrinh * 0.3 + d.DiemThi * 0.7) >= 5.5 THEN 2.0
                        WHEN (d.DiemQuaTrinh * 0.3 + d.DiemThi * 0.7) >= 4.0 THEN 1.0
                        ELSE 0.0
                    END * m.SoTinChi) / NULLIF(SUM(m.SoTinChi), 0) AS GPA_4
                FROM diem d
                JOIN monhoc m ON TRIM(d.MaMon) = TRIM(m.MaMon)
                WHERE d.DiemQuaTrinh IS NOT NULL AND d.DiemThi IS NOT NULL AND m.SoTinChi > 0
                GROUP BY d.MaSV;
            """)
            print("[Manager] Đã tạo bảng tạm temp_gpa.")

            # Bước 4b: Sử dụng Window Function (ROW_NUMBER()) để xếp hạng
            top_student_query = """
                WITH RankedStudents AS (
                    SELECT
                        TRIM(s.MaSV) AS MaSV,
                        s.HoTen,
                        k.TenKhoa,
                        tg.GPA_4,
                        ROW_NUMBER() OVER(PARTITION BY s.MaKhoa ORDER BY tg.GPA_4 DESC) as rn
                    FROM students s
                    JOIN khoa k ON s.MaKhoa = k.MaKhoa
                    JOIN temp_gpa tg ON TRIM(s.MaSV) = tg.MaSV
                )
                SELECT MaSV, HoTen, TenKhoa, GPA_4
                FROM RankedStudents
                WHERE rn = 1;
            """
            cursor.execute(top_student_query)
            top_students_raw = cursor.fetchall()
            
            # Bổ sung GPA 10 và Xếp loại
            stats['top_students_by_khoa'] = []
            for sv in top_students_raw:
                gpa_4 = sv['GPA_4']
                # Tính lại gpa_10
                gpa_10, _, _, _ = self.calculate_student_gpa(sv['MaSV'], diem_dat_he4)
                
                sv['GPA_10'] = gpa_10
                sv['XepLoai'] = self.classify_gpa_4(gpa_4)
                stats['top_students_by_khoa'].append(sv)

            print(f"[Manager] Thống kê tổng quan: {stats}")
            
        except mysql.connector.Error as err:
            print(f"[Manager] Lỗi khi lấy thống kê tổng quan: {err}")
            stats['top_students_by_khoa'] = []
            if "doesn't exist" in str(err): pass
            elif "syntax" in str(err).lower():
                 print("[Manager] Lỗi cú pháp SQL - có thể do phiên bản MySQL < 8.0 không hỗ trợ Window Functions.")
                 messagebox.showwarning("Lỗi Thống kê", "Không thể tải thống kê Top Sinh viên.\n(Có thể phiên bản MySQL không hỗ trợ).", parent=None)
            else:
                 messagebox.showerror("Lỗi DB", f"Lỗi khi tải thống kê: {err}")
        finally:
            cursor.execute("DROP TEMPORARY TABLE IF EXISTS temp_gpa;") # Xóa bảng tạm
            cursor.close()
        return stats
        
    # --- Hàm lấy tài khoản (cho Admin) ---
    def get_all_accounts(self):
        """Lấy tất cả tài khoản."""
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT t.Username, t.Role, t.MaKhoa, k.TenKhoa 
                FROM taikhoan t
                LEFT JOIN khoa k ON t.MaKhoa = k.MaKhoa
                ORDER BY t.Role, t.Username
            """
            cursor.execute(query)
            return cursor.fetchall()
        except mysql.connector.Error as err:
            messagebox.showerror("Lỗi DB", f"Lỗi khi tải danh sách tài khoản: {err}")
            return None
        finally:
            cursor.close()

    def add_account(self, data):
        """Thêm tài khoản mới (GV hoặc SV)."""
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối."
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT Username FROM taikhoan WHERE TRIM(Username) = %s", (data["Username"],))
            if cursor.fetchone():
                return False, f"Tên đăng nhập '{data['Username']}' đã tồn tại."
            
            sql = "INSERT INTO taikhoan (Username, Password, Role, MaKhoa) VALUES (%s, %s, %s, %s)"
            val = (data["Username"].strip(), data["Password"], data["Role"], data["MaKhoa"])
            cursor.execute(sql, val)
            conn.commit()
            return True, "Thêm tài khoản thành công!"
        except mysql.connector.Error as err:
            conn.rollback()
            return False, f"Lỗi khi thêm tài khoản: {err}"
        finally:
            cursor.close()
            
    def update_account(self, data):
        """Cập nhật tài khoản (Role, MaKhoa, và Password nếu có)."""
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối."
        cursor = conn.cursor()
        try:
            if data["Password"]: # Nếu có nhập mật khẩu mới
                sql = "UPDATE taikhoan SET Password = %s, Role = %s, MaKhoa = %s WHERE TRIM(Username) = %s"
                val = (data["Password"], data["Role"], data["MaKhoa"], data["Username"])
            else: # Nếu không đổi mật khẩu
                sql = "UPDATE taikhoan SET Role = %s, MaKhoa = %s WHERE TRIM(Username) = %s"
                val = (data["Role"], data["MaKhoa"], data["Username"])
                
            cursor.execute(sql, val)
            conn.commit()
            if cursor.rowcount == 0:
                 return False, f"Không tìm thấy tài khoản '{data['Username']}' để cập nhật."
            return True, "Cập nhật tài khoản thành công!"
        except mysql.connector.Error as err:
            conn.rollback()
            return False, f"Lỗi khi cập nhật tài khoản: {err}"
        finally:
            cursor.close()

    def delete_account(self, username):
        """Xóa một tài khoản (GV hoặc SV)."""
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối."
        cursor = conn.cursor()
        try:
            sql = "DELETE FROM taikhoan WHERE TRIM(Username) = %s AND Role != 'Admin'"
            cursor.execute(sql, (username,))
            conn.commit()
            if cursor.rowcount == 0:
                 return False, f"Không tìm thấy tài khoản '{username}' (hoặc đó là Admin) để xóa."
            return True, "Xóa tài khoản thành công!"
        except mysql.connector.Error as err:
            conn.rollback()
            return False, f"Lỗi khi xóa tài khoản: {err}"
        finally:
            cursor.close()

    # --- Hàm tính điểm (static) ---
    @staticmethod
    def calculate_final_grade(qt_str, thi_str):
        """Tính điểm tổng kết (static để có thể gọi từ bên ngoài)."""
        try:
            qt = float(qt_str) if qt_str not in [None, ''] else None
            thi = float(thi_str) if thi_str not in [None, ''] else None
            if qt is None or thi is None: return None, None, ""
            diem_tk10 = round(qt * 0.3 + thi * 0.7, 1)
            if diem_tk10 >= 8.5: diem_tk4, diem_chu = 4.0, "A"
            elif diem_tk10 >= 7.0: diem_tk4, diem_chu = 3.0, "B"
            elif diem_tk10 >= 5.5: diem_tk4, diem_chu = 2.0, "C"
            elif diem_tk10 >= 4.0: diem_tk4, diem_chu = 1.0, "D"
            else: diem_tk4, diem_chu = 0.0, "F"
            return diem_tk10, diem_tk4, diem_chu
        except (ValueError, TypeError): return None, None, ""

    @staticmethod
    def classify_gpa_4(gpa_4):
        """Phân loại học lực dựa trên GPA hệ 4."""
        if gpa_4 is None: return "Chưa xếp loại"
        if gpa_4 >= 3.6: return "Xuất sắc"
        if gpa_4 >= 3.2: return "Giỏi"
        if gpa_4 >= 2.5: return "Khá"
        if gpa_4 >= 2.0: return "Trung bình"
        if gpa_4 >= 1.0: return "Yếu"
        return "Kém"
        
    @staticmethod
    def extract_major_from_class(class_name):
        """Trích xuất mã ngành từ tên lớp (ví dụ: '25CNTT' -> 'CNTT')."""
        if not class_name: return None
        match = re.search(r'\d+([A-Z]{2,})', class_name)
        if match:
            return match.group(1)
        match = re.search(r'([A-Z]{2,})$', class_name)
        return match.group(1) if match else None