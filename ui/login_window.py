import tkinter as tk
from tkinter import ttk, messagebox, font # Vẫn cần ttk cho Entry

class LoginWindow:
    """
    Cửa sổ giao diện đăng nhập (Thiết kế lại).
    Sử dụng tk.Button và tk.Label (thay vì ttk) để đảm bảo tùy chỉnh
    màu sắc (bg, fg) hoạt động ổn định.
    """
    def __init__(self, master, controller):
        self.master = master
        self.controller = controller
        master.title("Đăng nhập")
        master.geometry("650x350")
        master.resizable(False, False)
        
        # --- Định nghĩa Màu sắc và Font (chỉ dùng cho cửa sổ này) ---
        # (Lấy từ file styles.py để đồng bộ)
        COLOR_PRIMARY = "#1976D2"      # Xanh dương đậm
        COLOR_PRIMARY_ACTIVE = "#42A5F5" # Xanh nhạt (khi nhấn nút)
        COLOR_WHITE = "#FFFFFF"
        COLOR_LINK_BLUE = "#0078D7"
        
        # Định nghĩa font (dạng string, an toàn cho tk)
        FONT_TITLE = "Segoe_UI 16 bold"
        FONT_LABEL = "Segoe_UI 11"
        FONT_BUTTON = "Segoe_UI 11 bold"
        FONT_LINK = "Segoe_UI 9 underline"

        master.configure(bg=COLOR_WHITE) # Nền cửa sổ trắng

        # --- Frame chính ---
        main_frame = tk.Frame(master, bg=COLOR_WHITE, padx=40, pady=30)
        main_frame.pack(side="top", fill="both", expand=True)

        # --- Tiêu đề ---
        title_label = tk.Label(main_frame, text="Hệ thống Quản Lý Điểm Sinh Viên",
                               fg=COLOR_PRIMARY,
                               bg=COLOR_WHITE,
                               font=FONT_TITLE)
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 25))

        # --- Tên đăng nhập ---
        tk.Label(main_frame, text="Tên đăng nhập:", font=FONT_LABEL, bg=COLOR_WHITE).grid(row=1, column=0, sticky="w", padx=(0,10), pady=5)
        # (Chúng ta vẫn dùng ttk.Entry vì nó đẹp hơn và ít lỗi style)
        self.username_entry = ttk.Entry(main_frame, font=FONT_LABEL)
        self.username_entry.grid(row=1, column=1, sticky="ew", ipady=4, pady=5)
        self.username_entry.focus_set()
        self.username_entry.bind("<Return>", self._perform_login)

        # --- Mật khẩu ---
        tk.Label(main_frame, text="Mật khẩu:", font=FONT_LABEL, bg=COLOR_WHITE).grid(row=2, column=0, sticky="w", padx=(0, 10), pady=5)
        self.password_entry = ttk.Entry(main_frame, show="*", font=FONT_LABEL)
        self.password_entry.grid(row=2, column=1, sticky="ew", ipady=4, pady=5)
        self.password_entry.bind("<Return>", self._perform_login)

        main_frame.columnconfigure(1, weight=1) # Cột Entry giãn ra

        # --- Nút Đăng nhập (Dùng tk.Button) ---
        login_button = tk.Button(main_frame, text="Đăng nhập",
                                 command=self._perform_login,
                                 font=FONT_BUTTON,
                                 bg=COLOR_PRIMARY,       # Màu nền (hoạt động 100%)
                                 fg=COLOR_WHITE,       # Màu chữ (hoạt động 100%)
                                 relief="flat",          # Bỏ viền
                                 activebackground=COLOR_PRIMARY_ACTIVE, # Màu khi nhấn
                                 activeforeground=COLOR_WHITE,
                                 cursor="hand2")
        login_button.grid(row=3, column=0, columnspan=2, pady=(20, 10), sticky="ew", ipady=4)

        # --- Liên kết Quên/Đổi mật khẩu ---
        link_frame = tk.Frame(main_frame, bg=COLOR_WHITE)
        link_frame.grid(row=4, column=0, columnspan=2, pady=(10, 0))

        forgot_password_label = tk.Label(link_frame, text="Quên mật khẩu?", 
                                         font=FONT_LINK, 
                                         fg=COLOR_LINK_BLUE, 
                                         bg=COLOR_WHITE, 
                                         cursor="hand2")
        forgot_password_label.pack(side="left", padx=5)
        forgot_password_label.bind("<Button-1>", self._forgot_password)

        change_password_label = tk.Label(link_frame, text="Đổi mật khẩu", 
                                         font=FONT_LINK, 
                                         fg=COLOR_LINK_BLUE, 
                                         bg=COLOR_WHITE, 
                                         cursor="hand2")
        change_password_label.pack(side="left", padx=5)
        change_password_label.bind("<Button-1>", self._change_password)


    def _perform_login(self, event=None):
        """Lấy thông tin từ Entry và gọi attempt_login của controller."""
        username = self.username_entry.get()
        password = self.password_entry.get()
        if not username or not password:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Tên đăng nhập và Mật khẩu.", parent=self.master)
            return

        # Vô hiệu hóa nút và đổi text để báo đang tải
        # (Cần lưu lại nút để làm việc này, hoặc bỏ qua)
        # self.login_button.config(text="Đang đăng nhập...", state="disabled")
        # self.master.update_idletasks() # Cập nhật giao diện
        
        self.controller.attempt_login(username, password)
        
        # Bật lại nút (nếu đăng nhập thất bại)
        # self.login_button.config(text="Đăng nhập", state="normal")


    # --- Hàm xử lý sự kiện cho các link ---
    def _forgot_password(self, event=None):
        """Gọi hàm mở cửa sổ quên mật khẩu từ controller."""
        self.controller.open_forgot_password_window()

    def _change_password(self, event=None):
        """Hàm xử lý khi nhấn Đổi mật khẩu."""
        messagebox.showinfo("Thông báo", "Chức năng 'Đổi mật khẩu' có sẵn sau khi đăng nhập.", parent=self.master)