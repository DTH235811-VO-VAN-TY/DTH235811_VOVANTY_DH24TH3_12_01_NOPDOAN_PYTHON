import mysql.connector
from tkinter import messagebox

class DBConnector:
    """
    Quản lý kết nối đến cơ sở dữ liệu MySQL.
    Đảm bảo kết nối sử dụng UTF-8.
    """
    def __init__(self, config):
        self.config = config
        self.connection = None
        # THÊM MỚI: Chỉ định charset khi kết nối
        self.config['charset'] = 'utf8mb4'

    def get_connection(self):
        """
        Trả về đối tượng kết nối hiện tại hoặc tạo mới nếu chưa có hoặc bị đóng.
        """
        try:
            if self.connection is None or not self.connection.is_connected():
                print("Đang kết nối lại database...") # Thêm log để dễ theo dõi
                self.connection = mysql.connector.connect(**self.config)
                print("Kết nối database thành công!")
            return self.connection
        except mysql.connector.Error as err:
            # Hiển thị lỗi nghiêm trọng hơn nếu không kết nối được ban đầu
            messagebox.showerror("Lỗi Kết Nối Database Nghiêm Trọng", f"Không thể kết nối đến MySQL: {err}\nỨng dụng có thể không hoạt động đúng.")
            self.connection = None # Đặt lại connection là None nếu lỗi
            return None

    def close_connection(self):
        """Đóng kết nối nếu đang mở."""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Đã đóng kết nối database.")
            self.connection = None # Đặt lại là None sau khi đóng

