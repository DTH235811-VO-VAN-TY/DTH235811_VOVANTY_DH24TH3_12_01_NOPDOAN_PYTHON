import tkinter as tk
from tkinter import messagebox
import mysql.connector

class BaseWindow:
    """
    Lớp cơ sở cho các cửa sổ con.
    KHÔNG tự động kết nối hoặc ngắt kết nối DB toàn cục.
    """
    def __init__(self, master, db_connector, title, geometry):
        self.master = master
        self.db_connector = db_connector # Lưu trữ connector
        # Không tự động kết nối ở đây
        
        master.title(title)
        master.geometry(geometry)
        
        # SỬA LỖI: Không ghi đè protocol WM_DELETE_WINDOW ở đây.
        # AppController sẽ quản lý việc đóng cửa sổ con.
        # master.protocol("WM_DELETE_WINDOW", self._on_closing) 

    def get_connection(self):
        """Lấy kết nối (an toàn) từ controller thông qua db_connector."""
        # Lớp BaseWindow không nên tự kết nối, nó nên dùng connector
        # đã được controller quản lý
        if self.db_connector:
            return self.db_connector.get_connection()
        else:
            messagebox.showerror("Lỗi", "Không tìm thấy DB Connector.", parent=self.master)
            return None

    def _on_closing(self):
        """
        Hàm này (nếu được gọi) chỉ nên đóng cửa sổ hiện tại.
        Không nên đóng kết nối DB chung.
        """
        print(f"Cửa sổ '{self.master.title()}' đang đóng...")
        # Chỉ hủy cửa sổ Toplevel này
        self.master.destroy()