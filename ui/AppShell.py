import tkinter as tk
from tkinter import ttk, font, messagebox
from core.student_manager import StudentManager
# Import các frame con
from ui.HomeDashboardFrame import HomeDashboardFrame
from ui.main_window import StudentManagementWindow
from ui.SubjectManagementWindow import SubjectManagementWindow
from ui.StatisticsWindow import StatisticsWindow
from ui.AccountManagementWindow import AccountManagementWindow
from ui.grade_search_window import GradeSearchWindow
from ui.StudentGradeViewerWindow import StudentGradeViewerWindow
# SỬA: Import frame Nhập điểm
from ui.grade_entry_window import EnterGradesDetailWindow


class AppShell:
    """
    Cửa sổ ứng dụng chính (App Shell) với Sidebar điều hướng.
    SỬA: Thêm frame "EnterGrades" (Nhập điểm) và logic điều hướng.
    """
    def __init__(self, master, db_connector, controller, role, ma_khoa, ma_sv):
        self.master = master
        self.db_connector = db_connector
        self.controller = controller
        self.role = role
        self.ma_khoa_gv = ma_khoa # Mã khoa của GV hoặc SV (None nếu Admin)
        self.ma_sv = ma_sv     # MaSV (None nếu GV/Admin)
        
        self.student_manager = StudentManager(self.db_connector) # Cần để lấy tên Khoa
        self.ten_khoa = ""
        
        # SỬA LỖI: Sử dụng self.ma_khoa_gv (đã được gán ở trên)
        if self.ma_khoa_gv: 
             khoa_info = self.student_manager.get_khoa_info(self.ma_khoa_gv) # Dùng ma_khoa_gv
             if khoa_info: self.ten_khoa = khoa_info.get('TenKhoa', self.ma_khoa_gv) # Lấy TenKhoa
        
        # Xác định tiêu đề
        if self.role == 'Admin':
            title = "Hệ thống Quản lý (ADMINISTRATOR)"
            sidebar_title = "ADMINISTRATOR"
        elif self.role == 'Teacher':
            title = f"Hệ thống Quản lý - GV Khoa {self.ten_khoa}" # Giờ đã có ten_khoa
            sidebar_title = f"GV KHOA {self.ma_khoa_gv}"
        else: # Student
            title = f"Cổng thông tin Sinh viên - {self.ma_sv}"
            sidebar_title = f"SINH VIÊN\n{self.ma_sv}"

        self.master.title(title)
        self.master.geometry("1280x720")
        self.master.resizable(True, True)
        self.master.configure(bg='white')
        
        # Định nghĩa font
        try:
            self.font_bold = font.Font(family="Segoe UI", size=10, weight="bold")
        except tk.TclError:
            self.font_bold = font.Font(weight="bold") # Fallback
        
        # Lưu các frame đã tạo
        self.frames = {}
        self.current_frame_key = None # Theo dõi frame đang hiển thị
        
        self._create_styles() # Gọi hàm định nghĩa style
        self._create_widgets(sidebar_title) # Truyền sidebar_title
        
        # Hiển thị frame Trang chủ (Home) đầu tiên
        self.show_frame("Home")

    def _create_styles(self):
        """Định nghĩa các style màu sắc cho AppShell."""
        self.COLOR_DARK_BLUE = "#2C3E50"
        self.COLOR_LIGHT_TEXT = "#ECF0F1"
        self.COLOR_PRIMARY = "#1976D2"
        self.COLOR_PRIMARY_ACTIVE = "#42A5F5"
        self.COLOR_RED = "#E74C3C"
        self.COLOR_RED_ACTIVE = "#C0392B"
        self.COLOR_WHITE = "#FFFFFF"
        
        # Style cho các nút tk.Button trên Sidebar
        self.nav_btn_config = {
            "font": ("Segoe UI", 11, "bold"),
            "bg": self.COLOR_DARK_BLUE,
            "fg": self.COLOR_LIGHT_TEXT,
            "relief": "flat", "borderwidth": 0,
            "activebackground": self.COLOR_PRIMARY_ACTIVE,
            "activeforeground": self.COLOR_WHITE,
            "anchor": "w", "justify": "left", "padx": 15, "pady": 10
        }
        self.nav_btn_active_config = {
            "font": ("Segoe UI", 11, "bold"),
            "bg": self.COLOR_PRIMARY,
            "fg": self.COLOR_WHITE,
            "relief": "flat", "borderwidth": 0,
            "activebackground": self.COLOR_PRIMARY,
            "activeforeground": self.COLOR_WHITE,
            "anchor": "w", "justify": "left", "padx": 15, "pady": 10
        }
        self.logout_btn_config = {
            "font": ("Segoe UI", 11, "bold"),
            "bg": self.COLOR_RED,
            "fg": self.COLOR_WHITE,
            "relief": "flat", "borderwidth": 0,
            "activebackground": self.COLOR_RED_ACTIVE,
            "activeforeground": self.COLOR_WHITE,
            "anchor": "w", "justify": "left", "padx": 15, "pady": 10
        }

    def _create_widgets(self, sidebar_title):
        # --- 1. Header Bar (Thanh tiêu đề trên cùng) ---
        self.header_frame = ttk.Frame(self.master, style='Header.TFrame', height=50)
        self.header_frame.pack(side="top", fill="x")
        
        ttk.Label(self.header_frame, text="HỆ THỐNG QUẢN LÝ ĐIỂM SINH VIÊN", 
                  style='Header.TLabel').pack(side="left", padx=20, pady=10)
        
        # --- 2. Sidebar (Thanh điều hướng bên trái) ---
        self.sidebar_frame = tk.Frame(self.master, width=220, bg=self.COLOR_DARK_BLUE) # Dùng tk.Frame
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False) # Ngăn co lại

        # Tiêu đề Sidebar (dùng tk.Label)
        tk.Label(self.sidebar_frame, text=sidebar_title, 
                 font=("Segoe UI", 12, "bold"), 
                 bg=self.COLOR_DARK_BLUE, fg=self.COLOR_LIGHT_TEXT, 
                 pady=15, wraplength=200).pack(pady=(10, 5), padx=10) # Thêm wraplength
        
        ttk.Separator(self.sidebar_frame, orient='horizontal').pack(fill='x', padx=10, pady=(0, 10))

        # --- Các nút điều hướng ---
        self.nav_buttons = {}
        
        if self.role == 'Admin' or self.role == 'Teacher':
            nav_buttons = {
                "Home": "🏠 Trang chủ",
                "ManageStudents": "👤 Quản lý SV & Điểm",
                "ManageSubjects": "📚 Quản lý Môn học",
                "Statistics": "📊 Thống kê Khoa"
            }
            if self.role == 'Admin':
                nav_buttons["ViewGradesAdmin"] = "🔍 Tra cứu Điểm SV"
                nav_buttons["ManageAccounts"] = "⚙️ Quản lý Tài khoản"
        else: # Student
            nav_buttons = {
                "Home": "🏠 Trang chủ",
                "ViewGrades": "🎓 Xem Bảng điểm"
            }

        # Tạo các nút
        for key, text in nav_buttons.items():
            btn = tk.Button(self.sidebar_frame, text=f"  {text}", 
                            command=lambda k=key: self.show_frame(k),
                            **self.nav_btn_config) # Áp dụng config
            btn.pack(fill='x', padx=10, pady=5)
            self.nav_buttons[key] = btn
            
        # Nút Đổi mật khẩu (chung)
        self.nav_buttons["ChangePassword"] = tk.Button(self.sidebar_frame, text="  🔑 Đổi Mật khẩu", 
                                                      command=self.controller.open_change_password_window,
                                                      **self.nav_btn_config)
        self.nav_buttons["ChangePassword"].pack(fill='x', padx=10, pady=5)

        # Nút Đăng xuất (ở dưới cùng)
        logout_button = tk.Button(self.sidebar_frame, text="  🚪 Đăng xuất", 
                                   command=self.controller.logout,
                                   **self.logout_btn_config)
        logout_button.pack(side="bottom", fill='x', padx=10, pady=10)

        # --- 3. Content Frame (Khung nội dung chính) ---
        self.content_frame = ttk.Frame(self.master, style='Content.TFrame', padding=10)
        self.content_frame.pack(side="right", fill="both", expand=True)

        # --- Tạo các frame con (nhưng chưa hiển thị) ---
        self.frames = {}
        
        # Frame chung cho cả 3 vai trò
        self.frames["Home"] = HomeDashboardFrame(self.content_frame, self.db_connector, self.controller, self.ma_khoa_gv, self.role, self.ma_sv, style='White.TFrame')
        self.frames["Home"].grid(row=0, column=0, sticky="nsew")

        if self.role == 'Admin' or self.role == 'Teacher':
            self.frames["ManageStudents"] = StudentManagementWindow(self.content_frame, self.db_connector, self.role, self.controller, self.ma_khoa_gv, style='White.TFrame')
            self.frames["ManageSubjects"] = SubjectManagementWindow(self.content_frame, self.db_connector, self.controller, self.role, self.ma_khoa_gv, style='White.TFrame')
            self.frames["Statistics"] = StatisticsWindow(self.content_frame, self.db_connector, self.controller, self.role, self.ma_khoa_gv, style='White.TFrame')
            self.frames["ManageStudents"].grid(row=0, column=0, sticky="nsew")
            self.frames["ManageSubjects"].grid(row=0, column=0, sticky="nsew")
            self.frames["Statistics"].grid(row=0, column=0, sticky="nsew")
            
            # SỬA: Thêm frame "EnterGrades" (Nhập điểm)
            # Nó được tạo cho cả Admin và Teacher
            self.frames["EnterGrades"] = EnterGradesDetailWindow(self.content_frame, self.db_connector, self.controller, style='White.TFrame')
            self.frames["EnterGrades"].grid(row=0, column=0, sticky="nsew")
             
        if self.role == 'Student':
            self.frames["ViewGrades"] = StudentGradeViewerWindow(self.content_frame, self.db_connector, self.controller, self.ma_sv, style='White.TFrame')
            self.frames["ViewGrades"].grid(row=0, column=0, sticky="nsew")
            
        # SỬA: Thêm các frame mới chỉ dành cho Admin
        if self.role == 'Admin':
            self.frames["ViewGradesAdmin"] = GradeSearchWindow(self.content_frame, self.db_connector, self.controller, style='White.TFrame')
            self.frames["ManageAccounts"] = AccountManagementWindow(self.content_frame, self.db_connector, self.controller, style='White.TFrame')
            self.frames["ViewGradesAdmin"].grid(row=0, column=0, sticky="nsew")
            self.frames["ManageAccounts"].grid(row=0, column=0, sticky="nsew")

        # Cấu hình grid của content_frame để frame con co giãn
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

    # --- HÀM NÀY ĐƯỢC SỬA ---
    def show_frame(self, frame_key, update_data=True):
        """
        Hiển thị frame được yêu cầu và cập nhật trạng thái nút.
        update_data=False: Chỉ hiển thị frame, không gọi hàm _load_data
        (Dùng khi điều hướng đến trang Nhập điểm).
        """
        print(f"AppShell: Hiển thị frame: {frame_key}, update_data={update_data}")
        
        # Xử lý các nút mở pop-up (CHỈ CÒN Đổi Mật khẩu)
        if frame_key == "ChangePassword":
            self.controller.open_change_password_window()
            return
        
        # Xử lý các frame nhúng
        try:
            frame = self.frames[frame_key]
            frame.tkraise() # Đưa frame lên trên cùng
            self.current_frame_key = frame_key
            
            # SỬA: Xác định nút nào cần được highlight
            # Nếu là "EnterGrades", thì highlight "ManageStudents"
            active_key = frame_key
            if frame_key == "EnterGrades":
                active_key = "ManageStudents"

            # Cập nhật style nút
            for key, btn in self.nav_buttons.items():
                if key == active_key: # Dùng active_key
                    btn.config(**self.nav_btn_active_config)
                elif key in ["ChangePassword"]: # Bỏ qua nút không đổi frame
                    btn.config(**self.nav_btn_config) # Đảm bảo nó reset về bt
                else:
                    btn.config(**self.nav_btn_config)
                    
            # SỬA: Chỉ tải lại dữ liệu nếu được yêu cầu
            if update_data:
                print(f"AppShell: Đang gọi hàm tải dữ liệu cho {frame_key}...")
                if hasattr(frame, '_load_statistics'):
                    frame._load_statistics()
                elif hasattr(frame, '_load_data'):
                    frame._load_data(clear_search=True) # Luôn clear khi chuyển tab
                elif hasattr(frame, '_load_subjects'):
                    frame._load_subjects()
                elif hasattr(frame, '_load_and_display_data'):
                    frame._load_and_display_data()
                elif hasattr(frame, '_load_and_draw_stats'):
                     frame._load_and_draw_stats()
            else:
                 print(f"AppShell: Hiển thị {frame_key} (dữ liệu đã được tải thủ công).")
                    
        except KeyError:
            print(f"Lỗi: Không tìm thấy frame '{frame_key}'")
        except Exception as e:
            print(f"Lỗi khi chuyển frame '{frame_key}': {e}")
            import traceback
            traceback.print_exc() # In traceback đầy đủ
            messagebox.showerror("Lỗi", f"Không thể tải trang '{frame_key}':\n{e}")