import tkinter as tk
from tkinter import messagebox
# Import các thành phần cần thiết
from database.db_connector import DBConnector
from core.auth_manager import AuthManager
from core.student_manager import StudentManager # Cần để lấy thông tin SV
from ui.login_window import LoginWindow
# Import các cửa sổ/frame mới
from ui.AppShell import AppShell 
from ui.StudentGradeViewerWindow import StudentGradeViewerWindow
from ui.forgot_password_window import ForgotPasswordWindow
from ui.change_password_window import ChangePasswordWindow
# ... (các import khác của bạn) ...
from ui.grade_entry_window import EnterGradesDetailWindow 
from ui.grade_search_window import GradeSearchWindow
from ui.AccountManagementWindow import AccountManagementWindow

# SỬA: Thêm import cho cửa sổ loading
from ui.loading_window import LoadingWindow


class AppController:
    """
    Quản lý luồng chính của ứng dụng.
    SỬA: Thêm màn hình loading.
    """
    def __init__(self, master):
        self.master = master
        self.master.withdraw() 

        # --- Khởi tạo các thành phần cốt lõi ---
        self.db_config = {
            "host": "localhost",
            "user": "root",
            "password": "vanty123ag", # THAY ĐỔI MẬT KHẨU CỦA BẠN
            "database": "qldsv_db",
            "charset": "utf8mb4"
        }
        self.db_connector = DBConnector(self.db_config)
        self.auth_manager = AuthManager(self.db_connector)
        self.student_manager = StudentManager(self.db_connector)

        # --- Trạng thái ứng dụng ---
        self.current_user_role = None
        self.current_username = None
        self.current_ma_khoa = None 
        
        self.active_child_windows = {} 
        self.login_window = None
        self.main_app_shell = None 

        # --- Bắt đầu luồng ứng dụng ---
        self.show_login_window()

    def show_login_window(self):
        # (Hàm này giữ nguyên)
        self._close_window('app_shell')
        win_key = 'login'
        if self._is_window_open(win_key): return
        self.login_window = tk.Toplevel(self.master)
        self.login_window.protocol("WM_DELETE_WINDOW", self.on_app_exit)
        self.active_child_windows[win_key] = self.login_window
        LoginWindow(self.login_window, self)

    # --- SỬA HÀM NÀY ---
    def attempt_login(self, username, password):
        """Xử lý yêu cầu đăng nhập."""
        authenticated, result = self.auth_manager.authenticate_user(username, password)

        if authenticated:
            self.current_user_role = result['role']
            self.current_username = username
            self.current_ma_khoa = None # Đặt lại

            if self.current_user_role == 'Teacher':
                self.current_ma_khoa = result.get('ma_khoa')
                if not self.current_ma_khoa:
                     messagebox.showerror("Lỗi Tài khoản", "Tài khoản Giáo viên chưa được gán Khoa.")
                     return
            elif self.current_user_role == 'Student':
                student_info = self.student_manager.get_student_details(self.current_username)
                if student_info:
                    self.current_ma_khoa = student_info.get('MaKhoa')
                else:
                    messagebox.showerror("Lỗi", "Không tìm thấy thông tin sinh viên tương ứng với tài khoản.")
                    return
            
            # --- SỬA LUỒNG ĐĂNG NHẬP ---
            
            # Code CŨ:
            # messagebox.showinfo("Đăng nhập thành công", f"Chào mừng {username}!")
            # self._close_window('login')
            # self.open_app_shell()
            
            # Code MỚI:
            # 1. Đóng cửa sổ login
            self._close_window('login')
            # 2. Hiển thị màn hình loading
            self.show_loading_screen()
            
            # --- KẾT THÚC SỬA ---
            
        else:
            messagebox.showerror("Đăng nhập thất bại", result)

    # --- THÊM HÀM MỚI ---
    def show_loading_screen(self):
        """Hiển thị màn hình loading và lên lịch mở AppShell."""
        win_key = 'loading'
        
        # 1. Tạo cửa sổ loading
        loader = LoadingWindow(self.master) 
        # 2. Lưu Toplevel của nó vào active_windows để quản lý
        self.active_child_windows[win_key] = loader.loading_win 
        
        # 3. Lên lịch tác vụ nặng (mở AppShell) sau 100ms
        #    Điều này cho phép cửa sổ loading hiển thị mượt mà trước
        self.master.after(100, self.load_main_app_task)

    # --- THÊM HÀM MỚI ---
    def load_main_app_task(self):
        """
        Tác vụ chạy sau khi loading.
        Thực hiện công việc nặng (mở AppShell) và sau đó đóng cửa sổ loading.
        """
        try:
            # 1. Mở AppShell (tác vụ nặng)
            self.open_app_shell()
            
            # 2. (Tùy chọn) Hiển thị thông báo chào mừng
            #    Nếu bạn vẫn muốn có thông báo, hãy để nó ở đây.
            #    Nó sẽ hiện lên trên AppShell sau khi tải xong.
            # messagebox.showinfo("Hoàn tất", f"Chào mừng {self.current_username}!", parent=self.main_app_shell.master)
            
        except Exception as e:
            print(f"Lỗi khi tải AppShell: {e}")
            messagebox.showerror("Lỗi", f"Không thể tải giao diện chính: {e}")
        finally:
            # 3. Luôn luôn đóng cửa sổ loading, ngay cả khi có lỗi
            self._close_window('loading')

    def open_app_shell(self):
        # (Hàm này giữ nguyên)
        win_key = 'app_shell'
        if self._is_window_open(win_key): return
        
        app_shell_win = tk.Toplevel(self.master) 
        
        app_shell_win.protocol("WM_DELETE_WINDOW", self.on_app_exit)
        self.active_child_windows[win_key] = app_shell_win
        
        app_shell_instance = AppShell(app_shell_win, self.db_connector, self, self.current_user_role, self.current_ma_khoa, self.current_username)
        self.main_app_shell = app_shell_instance 

    #
    # ... (Toàn bộ các hàm còn lại của app_controller.py giữ nguyên) ...
    # (như open_account_management, navigate_to_grade_entry, show_frame, _close_window, v.v...)
    #
    
    def open_account_management(self):
        win_key = "manage_accounts"
        if self._is_window_open_relative_to(win_key, self.main_app_shell.master): return 
        window = tk.Toplevel(self.main_app_shell.master) 
        self.active_child_windows[win_key] = window
        AccountManagementWindow(window, self.db_connector, self)
        window.protocol("WM_DELETE_WINDOW", lambda: self._on_child_window_close(win_key))

    def open_grade_search_window(self):
        win_key = "search_grades"
        if self._is_window_open_relative_to(win_key, self.main_app_shell.master): return 
        window = tk.Toplevel(self.main_app_shell.master) 
        self.active_child_windows[win_key] = window
        GradeSearchWindow(window, self.db_connector, self)
        window.protocol("WM_DELETE_WINDOW", lambda: self._on_child_window_close(win_key))

    def open_student_grade_viewer(self, ma_sv, parent_shell=None):
        win_key = f"view_grade_{ma_sv}"
        parent = parent_shell if (parent_shell and parent_shell.winfo_exists()) else self.master
        if self._is_window_open_relative_to(win_key, parent): return
        grade_viewer_win = tk.Toplevel(parent)
        self.active_child_windows[win_key] = grade_viewer_win
        student_info = self.student_manager.get_student_details(ma_sv)
        if not student_info:
            messagebox.showerror("Lỗi", "Không thể tải thông tin sinh viên.", parent=parent)
            return
        ho_ten = student_info.get('HoTen', 'N/A')
        grade_viewer_win.title(f"Bảng điểm - {ho_ten} ({ma_sv})")
        grade_viewer_win.geometry("1000x700")
        frame = StudentGradeViewerWindow(grade_viewer_win, self.db_connector, self, ma_sv)
        frame.pack(fill="both", expand=True)
        grade_viewer_win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_window_close(win_key))

    def open_forgot_password_window(self):
        win_key = 'forgot_password'
        parent = self.active_child_windows.get('login', self.master)
        if self._is_window_open_relative_to(win_key, parent): return
        forgot_win = tk.Toplevel(parent)
        self.active_child_windows[win_key] = forgot_win
        ForgotPasswordWindow(forgot_win, self)
        forgot_win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_window_close(win_key))

    def open_change_password_window(self):
        win_key = 'change_password'
        parent = self.active_child_windows.get('app_shell', self.master)
        if self._is_window_open_relative_to(win_key, parent): return
        if not self.current_username:
            messagebox.showwarning("Chưa đăng nhập", "Lỗi: Không tìm thấy người dùng hiện tại.", parent=parent)
            return
        change_win = tk.Toplevel(parent)
        self.active_child_windows[win_key] = change_win
        ChangePasswordWindow(change_win, self)
        change_win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_window_close(win_key))

    def logout(self):
        if messagebox.askokcancel("Đăng xuất", "Bạn có chắc chắn muốn đăng xuất không?"):
            child_keys = list(self.active_child_windows.keys())
            for key in child_keys:
                if key != 'login': 
                    self._close_window(key)
            self.current_user_role = None
            self.current_username = None
            self.current_ma_khoa = None
            self.main_app_shell = None
            self.show_login_window()

    def on_app_exit(self):
        if messagebox.askokcancel("Thoát", "Bạn có chắc chắn muốn thoát ứng dụng không?"):
            if self.db_connector:
                self.db_connector.close_connection()
            self.master.destroy()

    def navigate_to_grade_entry(self, ma_sv, ho_ten, lop, ma_khoa):
        print(f"[Controller] Điều hướng đến trang Nhập điểm cho SV: {ma_sv}")
        if self.main_app_shell and self.main_app_shell.master.winfo_exists():
            try:
                grade_frame = self.main_app_shell.frames.get("EnterGrades")
                if grade_frame:
                    grade_frame.load_student_data(ma_sv, ho_ten, lop, ma_khoa)
                    self.main_app_shell.show_frame("EnterGrades", update_data=False)
                else:
                    print("[Controller] Lỗi: Không tìm thấy frame 'EnterGrades' trong AppShell.")
                    messagebox.showerror("Lỗi Điều hướng", "Không tìm thấy trang Nhập điểm (EnterGrades).", parent=self.main_app_shell.master) 
            except Exception as e:
                 print(f"[Controller] Lỗi khi điều hướng đến EnterGrades: {e}")
                 messagebox.showerror("Lỗi", f"Lỗi khi mở trang Nhập điểm: {e}", parent=self.main_app_shell.master) 
        else:
            print("[Controller] Lỗi: main_app_shell không tồn tại.")

    def show_frame(self, frame_key):
        print(f"[Controller] Yêu cầu AppShell hiển thị frame: {frame_key}")
        if self.main_app_shell and self.main_app_shell.master.winfo_exists():
            self.main_app_shell.show_frame(frame_key, update_data=True) 

    def _is_window_open(self, window_key):
        window = self.active_child_windows.get(window_key)
        if window and window.winfo_exists():
            window.lift()
            return True
        return False
        
    def _is_window_open_relative_to(self, window_key, parent_window):
        window = self.active_child_windows.get(window_key)
        if window and window.winfo_exists():
            window.lift()
            messagebox.showwarning("Thông báo", "Cửa sổ này đã được mở.", parent=parent_window)
            return True
        return False

    def _close_window(self, window_key):
        window = self.active_child_windows.pop(window_key, None)
        if window and window.winfo_exists():
            window.destroy()

    def _on_child_window_close(self, window_key):
        print(f"Cửa sổ {window_key} đã đóng (từ nút X).")
        self._close_window(window_key)