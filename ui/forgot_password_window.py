
import tkinter as tk
from tkinter import ttk, messagebox
# Import BaseWindow nếu cần các chức năng chung (kết nối DB, etc.)
# from ui.base_window import BaseWindow
# Import AuthManager để gọi hàm lấy mật khẩu
from core.auth_manager import AuthManager

class ForgotPasswordWindow: # Kế thừa từ BaseWindow nếu cần
    """
    Cửa sổ đơn giản để người dùng nhập username và xem lại mật khẩu (DEMO ONLY).
    """
    def __init__(self, master, controller):
        self.master = master
        self.controller = controller # Tham chiếu đến AppController để lấy AuthManager
        self.auth_manager = self.controller.auth_manager # Lấy AuthManager

        master.title("Quên Mật khẩu")
        master.geometry("400x200")
        master.resizable(False, False)
        master.grab_set() # Giữ focus vào cửa sổ này
        master.configure(bg='white')

        main_frame = ttk.Frame(master, padding="20", style='White.TFrame')
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="Quên Mật khẩu", style="BlueTitle.TLabel", font=('Segoe UI', 16, 'bold')).pack(pady=(0, 15))

        ttk.Label(main_frame, text="Nhập Tên đăng nhập:", background='white', font=('Segoe UI', 10)).pack(anchor='w')
        self.username_entry = ttk.Entry(main_frame, font=('Segoe UI', 10), width=40)
        self.username_entry.pack(fill='x', pady=(0, 10))
        self.username_entry.focus_set()

        # Nút để thực hiện tìm kiếm
        # Sử dụng tk.Button để dễ tùy chỉnh màu
        find_button = tk.Button(main_frame, text="Tìm Mật khẩu",
                                command=self._find_password,
                                font=('Segoe UI', 10, 'bold'),
                                bg="#FFA500", # Màu cam
                                fg="white",
                                relief="flat",
                                padx=10, pady=5)
        find_button.pack(pady=10)


    def _find_password(self):
        """
        Lấy username từ Entry, gọi hàm trong AuthManager (phiên bản demo).
        Hiển thị mật khẩu nếu tìm thấy.
        """
        username = self.username_entry.get().strip()
        if not username:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Tên đăng nhập.", parent=self.master)
            return

        # Gọi hàm get_password_for_username từ AuthManager (hàm demo)
        password_found = self.auth_manager.get_password_for_username(username)

        if password_found is not None:
             # **CẢNH BÁO BẢO MẬT:** Chỉ hiển thị trong bản demo.
             # Không bao giờ làm điều này trong ứng dụng thực tế.
            messagebox.showinfo("Thông tin Mật khẩu (Demo)",
                                f"Tên đăng nhập: {username}\nMật khẩu của bạn là: {password_found}\n\n"
                                "**Lưu ý:** Đây chỉ là tính năng demo, không an toàn.",
                                parent=self.master)
            self.master.destroy() # Đóng cửa sổ sau khi hiển thị
        else:
            messagebox.showerror("Không tìm thấy", f"Không tìm thấy tài khoản nào với tên đăng nhập '{username}'.", parent=self.master)

