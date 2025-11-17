import tkinter as tk
from tkinter import ttk, messagebox
# SỬA: Bỏ BaseWindow
# from ui.base_window import BaseWindow
from core.student_manager import StudentManager

# SỬA: Kế thừa từ ttk.Frame
class GradeSearchWindow(ttk.Frame):
    """
    Frame cho phép Admin tìm kiếm Sinh viên theo Khoa/Lớp/MaSV
    để mở cửa sổ xem điểm chi tiết (StudentGradeViewerWindow).
    (Đã được chuyển đổi từ Toplevel sang Frame).
    """
    def __init__(self, master, db_connector, controller, **kwargs):
        self.controller = controller
        self.student_manager = StudentManager(db_connector)
        
        # SỬA: Gọi super() của ttk.Frame
        super().__init__(master, **kwargs) 
        # SỬA: Bỏ super() của BaseWindow
        # super().__init__(master, db_connector, "Tra cứu điểm Sinh viên (Admin)", "800x600")
        # self.master.resizable(True, True)
        
        # Thêm style nền trắng
        self.config(style='White.TFrame') 

        self.khoa_data = {} # {TenKhoa: MaKhoa}
        
        self._load_khoa_data()
        self._create_widgets()
        
        # SỬA: Tải dữ liệu ban đầu
        if self.khoa_data:
            # Đặt giá trị mặc định là khoa đầu tiên
            default_khoa = sorted(list(self.khoa_data.keys()))[0]
            self.filter_khoa_var.set(default_khoa)
            self._load_data(clear_search=True) # Tải dữ liệu ban đầu
        else:
             print("[GradeSearch] Không tìm thấy khoa nào để tải.")

    def _load_khoa_data(self):
        """Tải danh sách khoa."""
        khoa_list = self.student_manager.get_all_khoas()
        if khoa_list:
            self.khoa_data = {k.get("TenKhoa"): k.get("MaKhoa") for k in khoa_list}

    def _create_widgets(self):
        # SỬA: main_frame bây giờ là 'self'
        # main_frame = ttk.Frame(self.master, padding="10")
        # main_frame.pack(fill="both", expand=True)

        # --- Khung Lọc/Tìm kiếm ---
        # SỬA: Thêm 'self' làm cha và style
        search_frame = ttk.LabelFrame(self, text="Tìm kiếm Sinh viên", padding="10", style='White.TLabelframe')
        search_frame.pack(fill="x", pady=10, padx=10) # Thêm padx
        
        ttk.Label(search_frame, text="Lọc theo Khoa:", style='White.TLabel').grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.filter_khoa_var = tk.StringVar()
        self.filter_khoa_combo = ttk.Combobox(search_frame, textvariable=self.filter_khoa_var,
                                              values=sorted(list(self.khoa_data.keys())),
                                              state="readonly", width=25)
        self.filter_khoa_combo.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.filter_khoa_combo.bind("<<ComboboxSelected>>", self._on_khoa_filter_changed)

        ttk.Label(search_frame, text="Tìm theo Mã SV:", style='White.TLabel').grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.search_sv_entry = ttk.Entry(search_frame, width=20)
        self.search_sv_entry.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        
        search_button = ttk.Button(search_frame, text="Tìm", command=self._search_student)
        search_button.grid(row=0, column=4, padx=10, pady=5)
        
        show_all_button = ttk.Button(search_frame, text="Tải lại Khoa", command=self._on_khoa_filter_changed)
        show_all_button.grid(row=0, column=5, padx=5, pady=5)
        
        search_frame.columnconfigure(3, weight=1)

        # --- Treeview hiển thị Sinh viên ---
        # SỬA: Thêm 'self' làm cha và style
        tree_frame = ttk.LabelFrame(self, text="Danh sách Sinh viên", padding="10", style='White.TLabelframe')
        tree_frame.pack(fill="both", expand=True, pady=(0, 10), padx=10) # Thêm padx/pady

        columns = ("MaSV", "HoTen", "Lop", "TenKhoa")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        self.tree.heading("MaSV", text="Mã SV")
        self.tree.column("MaSV", width=100, anchor="center")
        self.tree.heading("HoTen", text="Họ Tên")
        self.tree.column("HoTen", width=200, anchor="w")
        self.tree.heading("Lop", text="Lớp")
        self.tree.column("Lop", width=120, anchor="w")
        self.tree.heading("TenKhoa", text="Khoa")
        self.tree.column("TenKhoa", width=150, anchor="w")
        
        self.tree.pack(fill="both", expand=True, side="left")
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        vsb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=vsb.set)
        
        # Bắt sự kiện double-click để xem điểm
        self.tree.bind("<Double-1>", self._on_student_double_click)

        # Hướng dẫn
        # SỬA: Thêm 'self' làm cha
        ttk.Label(self, text="* Nhấn đúp chuột vào sinh viên để xem bảng điểm chi tiết *", 
                  font=('Segoe UI', 9, 'italic'), foreground="blue", style='White.TLabel').pack(anchor="w", padx=10, side="bottom", pady=(0,5))

    # SỬA: Thêm hàm _load_data để AppShell gọi
    def _load_data(self, clear_search=False):
        """Hàm được AppShell gọi. Tải SV dựa trên khoa đang chọn."""
        if clear_search:
            if hasattr(self, 'search_sv_entry'): # Kiểm tra widget đã tồn tại
                self.search_sv_entry.delete(0, tk.END)
        
        # Chỉ cần gọi hàm filter thay đổi khoa
        self._on_khoa_filter_changed(event=None)

    def _on_khoa_filter_changed(self, event=None):
        """Tải lại danh sách SV khi chọn khoa mới."""
        selected_ten_khoa = self.filter_khoa_var.get()
        ma_khoa = self.khoa_data.get(selected_ten_khoa)
        if ma_khoa:
            self._load_students(ma_khoa)
            self.search_sv_entry.delete(0, tk.END) # Xóa ô tìm kiếm

    def _search_student(self, event=None):
        """Tìm sinh viên theo MaSV trong khoa đã chọn."""
        ma_sv_keyword = self.search_sv_entry.get().strip()
        if not ma_sv_keyword:
             # SỬA: parent=self
             messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Mã Sinh viên để tìm.", parent=self)
             return
             
        selected_ten_khoa = self.filter_khoa_var.get()
        ma_khoa = self.khoa_data.get(selected_ten_khoa)
        if not ma_khoa:
             # SỬA: parent=self
             messagebox.showerror("Lỗi", "Vui lòng chọn một khoa.", parent=self)
             return
             
        # Gọi hàm lọc với cả 2 tiêu chí
        self._load_students(ma_khoa, search_by="Mã SV", keyword=ma_sv_keyword)

    def _load_students(self, ma_khoa, search_by=None, keyword=None):
        """Tải danh sách sinh viên lên Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        students_data = self.student_manager.get_all_students_info_by_khoa(ma_khoa, search_by, keyword)
        if students_data:
            for student in students_data:
                values = (
                    student.get("MaSV", ""),
                    student.get("HoTen", ""),
                    student.get("Lop", ""),
                    student.get("TenKhoa", "")
                )
                self.tree.insert("", "end", values=values)
        
        if not students_data and keyword:
             # SỬA: parent=self
             messagebox.showinfo("Thông báo", f"Không tìm thấy sinh viên nào có Mã SV '{keyword}' trong khoa này.", parent=self)


    def _on_student_double_click(self, event=None):
        """Mở cửa sổ xem điểm khi nhấn đúp chuột."""
        selected_item = self.tree.focus()
        if not selected_item:
            return
            
        try:
            values = self.tree.item(selected_item, "values")
            ma_sv = values[0]
            
            # --- SỬA LỖI QUAN TRỌNG ---
            # self.master bây giờ là content_frame,
            # self.winfo_toplevel() mới là cửa sổ Toplevel của AppShell.
            # Cửa sổ xem điểm (vẫn là Toplevel) cần cha là AppShell.
            self.controller.open_student_grade_viewer(ma_sv, parent_shell=self.winfo_toplevel())
            
        except (IndexError, AttributeError) as e:
            # SỬA: parent=self
            messagebox.showerror("Lỗi", f"Không thể mở cửa sổ xem điểm: {e}", parent=self)