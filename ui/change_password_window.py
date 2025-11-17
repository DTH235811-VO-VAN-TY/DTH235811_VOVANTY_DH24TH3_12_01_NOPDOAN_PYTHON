import tkinter as tk
from tkinter import ttk, messagebox
from ui.base_window import BaseWindow # Import lớp cơ sở
# Không cần import AuthManager trực tiếp ở đây, controller sẽ xử lý

# Sửa: Đảm bảo tên lớp là ChangePasswordWindow (PascalCase)
class ChangePasswordWindow(BaseWindow):
    """
    Cửa sổ giao diện cho chức năng đổi mật khẩu.
    """
    def __init__(self, master, controller):
        self.controller = controller
        # Lấy username hiện tại từ controller
        self.current_username = self.controller.current_username
        # Gọi super().__init__ để kết nối DB (nếu cần, thường không cần DB ở đây)
        # Sử dụng db_connector từ controller
        super().__init__(master, self.controller.db_connector, "Đổi Mật khẩu", "400x250")
        self.master.resizable(False, False)
        self._create_widgets()

    def _create_widgets(self):
        main_frame = ttk.Frame(self.master, padding="20")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text=f"Đổi mật khẩu cho: {self.current_username}", font=('Segoe UI', 11, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky="w")

        ttk.Label(main_frame, text="Mật khẩu cũ:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.old_password_entry = ttk.Entry(main_frame, show="*")
        self.old_password_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        self.old_password_entry.focus_set() # Focus vào ô mật khẩu cũ

        ttk.Label(main_frame, text="Mật khẩu mới:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.new_password_entry = ttk.Entry(main_frame, show="*")
        self.new_password_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=5)

        ttk.Label(main_frame, text="Xác nhận MK mới:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.confirm_password_entry = ttk.Entry(main_frame, show="*")
        self.confirm_password_entry.grid(row=3, column=1, sticky="ew", padx=5, pady=5)

        # Frame chứa nút bấm
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=(20, 0))

        # Sử dụng ttk.Button
        save_button = ttk.Button(button_frame, text="Lưu thay đổi", command=self._save_new_password)
        save_button.pack(side="left", padx=10)

        cancel_button = ttk.Button(button_frame, text="Hủy bỏ", command=self.master.destroy)
        cancel_button.pack(side="left", padx=10)

        main_frame.columnconfigure(1, weight=1) # Cho phép cột entry mở rộng

    def _save_new_password(self):
        """Lấy thông tin, kiểm tra và gọi controller để đổi mật khẩu."""
        old_password = self.old_password_entry.get()
        new_password = self.new_password_entry.get()
        confirm_password = self.confirm_password_entry.get()

        if not all([old_password, new_password, confirm_password]):
            messagebox.showerror("Thiếu thông tin", "Vui lòng nhập đầy đủ các mật khẩu.", parent=self.master)
            return

        if new_password != confirm_password:
            messagebox.showerror("Lỗi", "Mật khẩu mới và xác nhận không khớp.", parent=self.master)
            # Xóa ô xác nhận và đặt lại focus
            self.confirm_password_entry.delete(0, tk.END)
            self.confirm_password_entry.focus_set()
            return

        if new_password == old_password:
             messagebox.showwarning("Cảnh báo", "Mật khẩu mới không được trùng với mật khẩu cũ.", parent=self.master)
             self.new_password_entry.delete(0, tk.END)
             self.confirm_password_entry.delete(0, tk.END)
             self.new_password_entry.focus_set()
             return

        # Gọi hàm đổi mật khẩu từ AuthManager thông qua Controller
        success, message = self.controller.auth_manager.change_password(self.current_username, old_password, new_password)

        if success:
            messagebox.showinfo("Thành công", message, parent=self.master)
            self.master.destroy() # Đóng cửa sổ đổi mật khẩu
        else:
            messagebox.showerror("Thất bại", message, parent=self.master)
            # Có thể xóa ô mật khẩu cũ nếu sai
            if "Mật khẩu cũ không đúng" in message:
                self.old_password_entry.delete(0, tk.END)
                self.old_password_entry.focus_set()

