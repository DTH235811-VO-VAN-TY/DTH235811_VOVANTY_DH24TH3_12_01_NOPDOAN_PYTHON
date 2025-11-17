import tkinter as tk
from tkinter import ttk
from ui.base_window import BaseWindow # Kế thừa BaseWindow để có kết nối
from core.student_manager import StudentManager # Cần để lấy Tên Khoa

class DashboardWindow(BaseWindow):
    """
    Cửa sổ Bảng điều khiển (Dashboard) hiển thị sau khi đăng nhập.
    Hiển thị các nút chức năng dựa trên vai trò (Role) của người dùng.
    """
    def __init__(self, master, db_connector, controller, role, ma_khoa=None, ma_sv=None):
        self.controller = controller
        self.role = role
        self.ma_khoa = ma_khoa # Mã khoa của Giáo viên hoặc Sinh viên
        self.ma_sv = ma_sv     # Mã sinh viên (nếu là Sinh viên)
        
        # Lấy Tên Khoa (nếu có) để hiển thị
        self.ten_khoa = ""
        if self.ma_khoa:
            try:
                # Cần StudentManager để lấy TenKhoa
                sm = StudentManager(db_connector)
                khoa_info = sm.get_khoa_info(self.ma_khoa)
                if khoa_info:
                    self.ten_khoa = khoa_info.get('TenKhoa', self.ma_khoa)
            except Exception as e:
                print(f"Lỗi khi lấy tên khoa: {e}")

        # Tạo tiêu đề dựa trên vai trò
        if self.role == 'Teacher':
            title = f"Bảng điều khiển - GV ({self.ten_khoa})"
        else:
            title = f"Bảng điều khiển - SV ({self.ma_sv})"

        super().__init__(master, db_connector, title, "500x350")
        self.master.resizable(False, False)

        self._create_widgets()
        
        # Gán controller cho master (để cửa sổ con có thể truy cập)
        self.master.controller = self.controller

    def _create_widgets(self):
        main_frame = ttk.Frame(self.master, padding="20")
        main_frame.pack(expand=True, fill="both")

        # Tiêu đề chào mừng
        if self.role == 'Teacher':
            welcome_text = f"Chào mừng Giáo viên Khoa {self.ten_khoa}"
        else:
            welcome_text = f"Chào mừng Sinh viên {self.ma_sv}"
        ttk.Label(main_frame, text=welcome_text, font=("Segoe UI", 16, "bold"), anchor="center").pack(pady=(0, 20))

        # --- Tạo các nút ---
        style = ttk.Style()
        # Style cho các nút chức năng chính
        style.configure("Dash.TButton", font=("Segoe UI", 12), padding=10)
        # Style cho nút Đăng xuất (có thể tùy chỉnh màu khác)
        style.configure("Logout.TButton", font=("Segoe UI", 12), padding=10, foreground="red")


        if self.role == "Teacher":
            # Chức năng của Giáo viên
            ttk.Button(main_frame, text="Quản lý Sinh viên & Điểm", style="Dash.TButton", 
                       command=self._open_student_management).pack(fill="x", pady=5)
                       
            ttk.Button(main_frame, text="Quản lý Môn học", style="Dash.TButton", 
                       command=self._open_subject_management).pack(fill="x", pady=5)

            # THÊM MỚI: Nút Thống kê Báo cáo
            ttk.Button(main_frame, text="Thống kê Báo cáo", style="Dash.TButton",
                       command=self._open_statistics).pack(fill="x", pady=5)

        elif self.role == "Student":
            # Chức năng của Sinh viên
            ttk.Button(main_frame, text="Xem Bảng điểm", style="Dash.TButton", 
                       command=self._open_grade_viewer).pack(fill="x", pady=5)

        # Chức năng chung (Đổi mật khẩu, Đăng xuất)
        ttk.Button(main_frame, text="Đổi Mật khẩu", style="Dash.TButton",
                   command=self._open_change_password).pack(fill="x", pady=5)
                   
        ttk.Button(main_frame, text="Đăng xuất", style="Logout.TButton", 
                   command=self.controller.logout).pack(fill="x", pady=(20, 5))

    # --- Các hàm gọi Controller ---
    def _open_student_management(self):
        self.controller.open_student_management(self.ma_khoa)

    def _open_subject_management(self):
        self.controller.open_subject_management(self.ma_khoa)
        
    def _open_statistics(self):
        # THÊM MỚI: Gọi hàm mở thống kê
        self.controller.open_statistics_window(self.ma_khoa)

    def _open_grade_viewer(self):
        self.controller.open_student_grade_viewer(self.ma_sv)

    def _open_change_password(self):
        self.controller.open_change_password_window()