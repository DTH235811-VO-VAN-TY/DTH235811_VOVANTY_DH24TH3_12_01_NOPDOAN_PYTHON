import tkinter as tk
from app_controller import AppController
# Import hàm cấu hình style từ tệp mới
from ui.styles import configure_styles 

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw() # Ẩn cửa sổ gốc ban đầu
    # --- Cấu hình Style ---
    configure_styles(root)
    # Khởi tạo bộ điều khiển chính
    controller = AppController(root)
    root.mainloop()