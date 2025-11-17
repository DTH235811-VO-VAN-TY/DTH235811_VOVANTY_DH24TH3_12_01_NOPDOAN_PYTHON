import mysql.connector
from tkinter import messagebox
import datetime

class AuthManager:
    """
    Xử lý logic xác thực người dùng (đăng nhập, đổi mật khẩu, quên mật khẩu)
    và quản lý tài khoản (cho Admin).
    """
    def __init__(self, db_connector):
        self.db_connector = db_connector

    def get_connection(self):
        """Lấy kết nối từ DBConnector."""
        conn = self.db_connector.get_connection()
        if conn is None or not conn.is_connected():
            print("[AuthManager] Kết nối DB bị mất. Đang thử kết nối lại...")
            conn = self.db_connector.connect()
            if conn is None or not conn.is_connected():
                print("[AuthManager] Lỗi: Không thể kết nối lại DB.")
                return None
        return conn

    def authenticate_user(self, username, password):
        """
        Xác thực người dùng dựa trên bảng 'taikhoan'.
        Trả về (True, {'role': ..., 'ma_khoa': ...}) nếu thành công.
        Trả về (False, "Thông báo lỗi") nếu thất bại.
        """
        conn = self.get_connection()
        if not conn:
            return False, "Không thể kết nối đến cơ sở dữ liệu."
            
        cursor = conn.cursor(dictionary=True)
        try:
            # Dùng TRIM() để loại bỏ khoảng trắng khi so sánh
            query = "SELECT Password, Role, MaKhoa FROM taikhoan WHERE TRIM(Username) = %s"
            cursor.execute(query, (username.strip(),))
            user_data = cursor.fetchone()
            
            if user_data:
                # So sánh mật khẩu (hiện tại là so sánh văn bản thuần túy)
                # TRONG THỰC TẾ: Cần hash mật khẩu
                if user_data['Password'] == password:
                    # Đăng nhập thành công
                    return True, {
                        'role': user_data['Role'],
                        'ma_khoa': user_data.get('MaKhoa') # Có thể là None (cho Admin, SV)
                    }
                else:
                    # Sai mật khẩu
                    return False, "Mật khẩu không chính xác."
            else:
                # Không tìm thấy username
                return False, f"Tên đăng nhập '{username}' không tồn tại."
                
        except mysql.connector.Error as err:
            print(f"Lỗi xác thực: {err}")
            return False, f"Lỗi cơ sở dữ liệu: {err}"
        finally:
            cursor.close()

    def get_password_for_username(self, username):
        """
        (Demo) Lấy mật khẩu cho chức năng "Quên mật khẩu".
        TRONG THỰC TẾ: KHÔNG BAO GIỜ LÀM VIỆC NÀY.
        """
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        try:
            query = "SELECT Password FROM taikhoan WHERE TRIM(Username) = %s"
            cursor.execute(query, (username.strip(),))
            result = cursor.fetchone()
            return result['Password'] if result else None
        except mysql.connector.Error as err:
            print(f"Lỗi get_password_for_username: {err}")
            return None
        finally:
            cursor.close()

    def change_password(self, username, old_password, new_password):
        """Thay đổi mật khẩu cho người dùng hiện tại."""
        conn = self.get_connection()
        if not conn: return False, "Không thể kết nối database."
        cursor = conn.cursor()
        try:
            # 1. Kiểm tra mật khẩu cũ
            query_check = "SELECT Password FROM taikhoan WHERE TRIM(Username) = %s"
            cursor.execute(query_check, (username,))
            result = cursor.fetchone()
            if not result:
                return False, "Không tìm thấy người dùng."
            
            # (Giả sử mật khẩu là text thuần)
            if result[0] != old_password:
                return False, "Mật khẩu cũ không chính xác."
                
            # 2. Cập nhật mật khẩu mới
            query_update = "UPDATE taikhoan SET Password = %s WHERE TRIM(Username) = %s"
            cursor.execute(query_update, (new_password, username))
            conn.commit()
            
            if cursor.rowcount == 0:
                return False, "Cập nhật thất bại (không tìm thấy hàng)."
                
            return True, "Đổi mật khẩu thành công!"
            
        except mysql.connector.Error as err:
            print(f"Lỗi change_password: {err}")
            conn.rollback()
            return False, f"Lỗi cơ sở dữ liệu: {err}"
        finally:
            cursor.close()

    # --- Các hàm mới cho Admin Quản lý Tài khoản ---

    def get_all_accounts(self):
        """Lấy tất cả tài khoản (trừ Admin)."""
        conn = self.get_connection()
        if not conn: return None
        cursor = conn.cursor(dictionary=True)
        try:
            # Lấy tất cả trừ Admin, sắp xếp theo Vai trò, rồi Tên
            query = """
                SELECT Username, Role, MaKhoa 
                FROM taikhoan 
                WHERE Role != 'Admin' 
                ORDER BY Role, Username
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