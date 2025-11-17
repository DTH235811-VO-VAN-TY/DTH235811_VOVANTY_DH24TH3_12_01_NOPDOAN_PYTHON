import tkinter as tk
from tkinter import ttk, messagebox
# Import matplotlib
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Cảnh báo: Thư viện 'matplotlib' chưa được cài đặt. Biểu đồ sẽ không hiển thị.")
    print("Chạy lệnh: pip install matplotlib")

# Sửa: Không kế thừa từ BaseWindow
class StatisticsWindow(ttk.Frame): # Sửa: Kế thừa từ ttk.Frame
    """
    Frame hiển thị Thống kê Xếp loại của Khoa (Biểu đồ tròn).
    Được nhúng vào AppShell.
    Sửa lỗi: Kế thừa từ ttk.Frame.
    """
    def __init__(self, master, db_connector, controller, role, ma_khoa_gv, **kwargs):
        super().__init__(master, **kwargs)
        self.master = master
        self.db_connector = db_connector
        self.controller = controller
        self.role = role
        self.ma_khoa_gv = ma_khoa_gv # Khoa của GV (None nếu là Admin)
        self.student_manager = self.controller.student_manager
        
        self.khoa_data = {} # {TenKhoa: MaKhoa}
        
        # Cấu hình style cho Frame (nền trắng)
        self.config(style='White.TFrame')

        self._load_khoa_data() # Tải danh sách khoa trước
        self._create_widgets()
        self._load_and_draw_stats() # Tải và vẽ thống kê

    def _load_khoa_data(self):
        """Tải danh sách khoa cho Combobox (nếu là Admin)."""
        if self.role != "Admin":
            # GV không cần tải, chỉ cần lấy tên khoa của mình
            khoa_info = self.student_manager.get_khoa_info(self.ma_khoa_gv)
            self.ten_khoa_gv = khoa_info.get('TenKhoa', self.ma_khoa_gv) if khoa_info else self.ma_khoa_gv
            return

        khoa_list = self.student_manager.get_all_khoas()
        if khoa_list:
            khoa_list.sort(key=lambda x: x['TenKhoa'])
            # Thêm "-- Tất cả Khoa --" cho Admin
            self.khoa_data["-- Tất cả Khoa --"] = None 
            for k in khoa_list:
                self.khoa_data[k.get("TenKhoa")] = k.get("MaKhoa")

    def _create_widgets(self):
        """Tạo giao diện."""
        
        header_frame = ttk.Frame(self, style='White.TFrame')
        header_frame.pack(fill="x", pady=10, padx=10)

        # Tiêu đề
        self.title_label = ttk.Label(header_frame, text="Thống kê Xếp loại Toàn khóa", 
                                     font=('Segoe UI', 16, 'bold'))#, style='White.TLabel')
        self.title_label.pack(side="left", anchor="w")
        
        # Combobox Lọc Khoa (Chỉ Admin)
        if self.role == "Admin":
            self.filter_khoa_var = tk.StringVar(value="-- Tất cả Khoa --")
            self.filter_khoa_combo = ttk.Combobox(header_frame, textvariable=self.filter_khoa_var,
                                                  values=list(self.khoa_data.keys()),
                                                  state="readonly", width=25)
            self.filter_khoa_combo.pack(side="right", padx=5)
            ttk.Label(header_frame, text="Xem thống kê Khoa:", style='White.TLabel').pack(side="right")
            self.filter_khoa_combo.bind("<<ComboboxSelected>>", self._load_and_draw_stats)

        # Khung chứa biểu đồ và bảng
        container = ttk.Frame(self, style='White.TFrame')
        container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # --- Khung Biểu đồ (Bên trái) ---
        self.chart_frame = ttk.Frame(container, style='White.TFrame')
        self.chart_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        if not MATPLOTLIB_AVAILABLE:
            ttk.Label(self.chart_frame, 
                      text="Không thể tải biểu đồ.\nVui lòng cài đặt thư viện 'matplotlib'.\n(Chạy: pip install matplotlib)", 
                      font=('Segoe UI', 10), foreground='red', background='white', justify='center'
                      ).pack(expand=True)
            
        # --- Khung Bảng thống kê (Bên phải) ---
        table_frame = ttk.LabelFrame(container, text="Chi tiết", padding="10", style='White.TLabelframe')
        table_frame.pack(side="right", fill="y")
        
        # Treeview cho bảng
        cols = ("XepLoai", "SoLuong")
        self.stats_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
        self.stats_tree.pack(fill="both", expand=True)
        
        self.stats_tree.heading("XepLoai", text="Xếp loại", anchor="w")
        self.stats_tree.heading("SoLuong", text="Số lượng SV", anchor="center")
        self.stats_tree.column("XepLoai", width=120, anchor="w")
        self.stats_tree.column("SoLuong", width=100, anchor="center")
        
        # Nút Tải lại
        ttk.Button(table_frame, text="Tải lại", command=self._load_and_draw_stats).pack(pady=10)


    def _load_and_draw_stats(self, event=None):
        """Lấy dữ liệu và vẽ biểu đồ."""
        
        # Xác định khoa cần thống kê
        ma_khoa_to_load = None
        title_khoa = "Toàn trường"
        if self.role == "Admin":
            selected_ten_khoa = self.filter_khoa_var.get()
            ma_khoa_to_load = self.khoa_data.get(selected_ten_khoa) # Sẽ là None nếu chọn "-- Tất cả Khoa --"
            if ma_khoa_to_load:
                title_khoa = f"Khoa {selected_ten_khoa}"
        else: # Teacher
            ma_khoa_to_load = self.ma_khoa_gv
            title_khoa = f"Khoa {self.ten_khoa_gv}"
            
        # Cập nhật tiêu đề chính
        self.title_label.config(text=f"Thống kê Xếp loại Toàn khóa - {title_khoa}")
        
        # 1. Lấy dữ liệu thống kê
        # Sử dụng ngưỡng điểm ĐẠT là 1.0 (Điểm D)
        stats_data = self.student_manager.get_khoa_statistics(ma_khoa_to_load, diem_dat_he4=1.0)
        
        # 2. Cập nhật Bảng (Treeview)
        for item in self.stats_tree.get_children():
            self.stats_tree.delete(item)
            
        if not stats_data:
            self.stats_tree.insert("", "end", values=("Không có dữ liệu", ""))
            self._clear_chart()
            return
            
        # Sắp xếp dữ liệu theo thứ tự xếp loại
        ordered_labels = ["Xuất sắc", "Giỏi", "Khá", "Trung bình", "Yếu", "Kém", "Chưa xếp loại"]
        sorted_stats = {}
        for label in ordered_labels:
            if label in stats_data:
                sorted_stats[label] = stats_data[label]
        
        # Điền vào Treeview
        total_students = 0
        for label, count in sorted_stats.items():
            self.stats_tree.insert("", "end", values=(label, count))
            total_students += count
        # Thêm dòng tổng
        self.stats_tree.insert("", "end", values=("Tổng cộng", total_students), tags=('total',))
        self.stats_tree.tag_configure('total', font=('Segoe UI', 10, 'bold'))

        # 3. Vẽ Biểu đồ (Nếu có matplotlib)
        if MATPLOTLIB_AVAILABLE:
            self._draw_pie_chart(sorted_stats)

    def _clear_chart(self):
        """Xóa biểu đồ cũ."""
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

    def _draw_pie_chart(self, stats_data):
        """Vẽ biểu đồ tròn bằng Matplotlib và nhúng vào Tkinter."""
        self._clear_chart() # Xóa biểu đồ cũ
        
        if not stats_data:
            ttk.Label(self.chart_frame, text="Không có dữ liệu để vẽ biểu đồ.", 
                      style='White.TLabel').pack(expand=True)
            return

        labels = stats_data.keys()
        sizes = stats_data.values()
        total = sum(sizes)
        
        # Màu sắc (ví dụ)
        colors = ['#4CAF50', '#8BC34A', '#CDDC39', '#FFEB3B', '#FFC107', '#FF9800', '#BDBDBD']
        # Đảm bảo đủ màu
        if len(colors) < len(labels):
            colors = plt.cm.get_cmap('Spectral')(range(len(labels)))
        else:
             colors = colors[:len(labels)]


        # Tạo Figure và Axes
        fig, ax = plt.subplots(figsize=(6, 4)) # Kích thước (width, height) in inches
        fig.patch.set_facecolor('white') # Nền figure trắng

        # Vẽ biểu đồ tròn
        wedges, texts, autotexts = ax.pie(
            sizes, 
            labels=None, # Tắt nhãn trên biểu đồ
            autopct=lambda pct: f"{pct:.1f}% ({int(round(pct/100.*total))})",
            startangle=140,
            colors=colors,
            pctdistance=0.85
        )
        
        # Chỉnh màu cho %
        plt.setp(autotexts, size=8, weight="bold", color="black")

        # Vẽ vòng tròn ở giữa để làm thành Donut chart (tùy chọn)
        centre_circle = plt.Circle((0,0),0.70,fc='white')
        fig.gca().add_artist(centre_circle)

        ax.axis('equal') # Đảm bảo hình tròn
        
        # Thêm Chú thích (Legend)
        ax.legend(wedges, labels,
                  title="Xếp loại",
                  loc="center left",
                  bbox_to_anchor=(1, 0, 0.5, 1), # Đặt legend bên ngoài biểu đồ
                  fontsize='small')
                  
        plt.tight_layout()

        # Nhúng biểu đồ vào Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)