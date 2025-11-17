import tkinter as tk
from tkinter import ttk

class LoadingWindow:
    """
    Một cửa sổ Toplevel đơn giản, không viền, hiển thị
    một thanh tiến trình (progress bar) để làm màn hình chờ.
    """
    def __init__(self, master):
        self.master = master
        self.loading_win = tk.Toplevel(master)
        
        # Thiết lập cửa sổ không viền
        self.loading_win.overrideredirect(True)
        
        # Định nghĩa style
        s = ttk.Style()
        # Màu nền cho Frame (màu xanh đậm giống sidebar)
        s.configure('Loading.TFrame', background='#2C3E50') 
        # Style cho Label (chữ trắng trên nền xanh)
        s.configure('Loading.TLabel', background='#2C3E50', foreground='white', font=('Segoe UI', 12))
        
        # Frame chính
        frame = ttk.Frame(self.loading_win, style='Loading.TFrame', padding=25)
        frame.pack()

        # Nhãn thông báo
        ttk.Label(frame, text="Đăng nhập thành công!", style='Loading.TLabel').pack(pady=(0, 10))
        ttk.Label(frame, text="Đang tải dữ liệu, vui lòng chờ...", style='Loading.TLabel').pack(pady=(0, 15))
        
        # Thanh tiến trình
        self.progress = ttk.Progressbar(frame, mode='indeterminate', length=350)
        self.progress.pack(pady=10, padx=20)
        self.progress.start(15) # Bắt đầu chạy animation

        # --- Canh giữa màn hình ---
        self.loading_win.withdraw() # Ẩn đi để tính toán vị trí
        self.loading_win.update_idletasks() # Cập nhật
        
        window_width = 400
        window_height = 160
        
        # Lấy kích thước màn hình
        screen_width = self.loading_win.winfo_screenwidth()
        screen_height = self.loading_win.winfo_screenheight()
        
        # Tính toán vị trí x, y
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        
        self.loading_win.geometry(f'{window_width}x{window_height}+{x}+{y}')
        
        # Hiển thị lại cửa sổ ở vị trí đã tính
        self.loading_win.deiconify() 
        self.loading_win.lift()
        self.loading_win.attributes('-topmost', True) # Luôn hiển thị trên cùng