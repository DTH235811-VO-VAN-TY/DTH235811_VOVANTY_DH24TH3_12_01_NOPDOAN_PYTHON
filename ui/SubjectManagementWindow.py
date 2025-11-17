import tkinter as tk
from tkinter import ttk, messagebox, font # Import font
# Sửa: Không kế thừa từ BaseWindow
from core.student_manager import StudentManager # Cần StudentManager

# Sửa lỗi: Kế thừa trực tiếp từ ttk.Frame
class SubjectManagementWindow(ttk.Frame):
    """
    Frame Quản lý Môn học (Thêm, Sửa, Xóa Môn học và Môn tiên quyết).
    Được nhúng vào AppShell.
    Sửa lỗi AttributeError: 'font_bold'.
    Cập nhật logic cho Admin.
    """
    def __init__(self, master, db_connector, controller, role, ma_khoa_gv, **kwargs):
        super().__init__(master, **kwargs) # Gọi __init__ của ttk.Frame
        
        self.master = master
        self.db_connector = db_connector
        self.ma_khoa_gv = ma_khoa_gv # Khoa của GV (hoặc None nếu là Admin)
        self.role = role
        self.controller = controller
        self.student_manager = StudentManager(self.db_connector)

        # SỬA LỖI: Định nghĩa font_bold
        self.font_bold = font.Font(family="Segoe UI", size=10, weight="bold")
        
        self.khoa_data = {} # Cache {TenKhoa: MaKhoa}
        self.subjects_cache = {} # Cache {MaMon: (TenMon, SoTC, HocKy)}
        
        self.config(style='White.TFrame')

        self._create_widgets()
        self._load_khoa_list_for_filter() # Tải danh sách khoa
        self._load_subjects() # Tải môn học cho khoa/Admin

    def _create_widgets(self):
        """Tạo giao diện"""
        
        # --- Tiêu đề ---
        self.title_label = ttk.Label(self, text=f"Quản lý Môn học", 
                                     font=('Segoe UI', 16, 'bold'), style='White.TLabel')
        self.title_label.pack(pady=10, padx=10, anchor="w")

        # --- Khung chính (chia 2 phần: Danh sách bên trái, Nhập liệu bên phải) ---
        main_pane = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        main_pane.pack(fill="both", expand=True, padx=10, pady=10)

        # --- Phần 1: Danh sách môn học (Bên trái) ---
        list_frame_outer = ttk.Frame(main_pane, style='White.TFrame')
        main_pane.add(list_frame_outer, weight=2)
        
        # Khung Lọc Khoa
        self.filter_frame = ttk.Frame(list_frame_outer, style='White.TFrame')
        self.filter_khoa_label = ttk.Label(self.filter_frame, text="Lọc theo Khoa:", style='White.TLabel')
        self.filter_khoa_var = tk.StringVar()
        self.filter_khoa_combo = ttk.Combobox(self.filter_frame, textvariable=self.filter_khoa_var, state="readonly", width=25)
        self.filter_khoa_combo.bind("<<ComboboxSelected>>", self._on_khoa_filter_changed)
        
        if self.role == "Admin":
            self.filter_khoa_label.pack(side="left", padx=(10,5), pady=5)
            self.filter_khoa_combo.pack(side="left", padx=5, pady=5)
        else: # GV
             self.filter_khoa_label.pack(side="left", padx=(10,5), pady=5)
             self.filter_khoa_combo.config(state="disabled") # Vô hiệu hóa
             self.filter_khoa_combo.pack(side="left", padx=5, pady=5)
        self.filter_frame.pack(fill="x")


        list_frame = ttk.LabelFrame(list_frame_outer, text="Danh sách Môn học", padding="10", style='White.TLabelframe')
        list_frame.pack(fill="both", expand=True, padx=10, pady=(0,10))

        tree_cols = ("MaMon", "TenMon", "SoTC", "HocKy", "MaKhoa")
        self.subjects_tree = ttk.Treeview(list_frame, columns=tree_cols, show="headings")
        self.subjects_tree.pack(fill="both", expand=True, side="left")
        
        headings = {"MaMon": "Mã Môn", "TenMon": "Tên Môn học", "SoTC": "Số TC", "HocKy": "Học kỳ", "MaKhoa": "Mã Khoa"}
        widths = {"MaMon": 80, "TenMon": 250, "SoTC": 50, "HocKy": 50, "MaKhoa": 80}
        for col, head in headings.items():
            self.subjects_tree.heading(col, text=head, anchor=tk.CENTER)
            self.subjects_tree.column(col, width=widths[col], anchor="w" if col == "TenMon" else "center")
            
        # Ẩn cột MaKhoa nếu là GV
        if self.role == "Teacher":
             self.subjects_tree.column("MaKhoa", width=0, stretch=tk.NO)
            
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.subjects_tree.yview)
        vsb.pack(side="right", fill="y")
        self.subjects_tree.configure(yscrollcommand=vsb.set)
        self.subjects_tree.bind("<<TreeviewSelect>>", self._on_subject_select)

        # --- Phần 2: Nhập liệu & Môn tiên quyết (Bên phải) ---
        details_frame_outer = ttk.Frame(main_pane, style='White.TFrame')
        main_pane.add(details_frame_outer, weight=1)

        # 2a. Khung nhập liệu môn học
        entry_frame = ttk.LabelFrame(details_frame_outer, text="Thông tin Môn học", padding="10", style='White.TLabelframe')
        entry_frame.pack(fill="x", pady=(0, 10))

        fields = ["Mã môn:", "Tên môn:", "Số tín chỉ:", "Học kỳ:"]
        self.entries = {}
        for i, field in enumerate(fields):
            ttk.Label(entry_frame, text=field, style='White.TLabel').grid(row=i, column=0, sticky="w", padx=5, pady=5)
            entry = ttk.Entry(entry_frame, width=30)
            entry.grid(row=i, column=1, sticky="ew", padx=5, pady=5)
            self.entries[field] = entry
            
        # Combobox chọn Khoa (Chỉ Admin)
        self.entry_khoa_label = ttk.Label(entry_frame, text="Khoa:", style='White.TLabel')
        self.entry_khoa_var = tk.StringVar()
        self.entry_khoa_combo = ttk.Combobox(entry_frame, textvariable=self.entry_khoa_var, state="readonly", width=28)
        
        if self.role == "Admin":
            self.entry_khoa_label.grid(row=len(fields), column=0, sticky="w", padx=5, pady=5)
            self.entry_khoa_combo.grid(row=len(fields), column=1, sticky="ew", padx=5, pady=5)
            
        entry_frame.columnconfigure(1, weight=1)

        # Nút chức năng cho môn học
        subject_btn_frame = ttk.Frame(entry_frame, style='White.TFrame')
        subject_btn_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=10)
        ttk.Button(subject_btn_frame, text="Thêm Môn", command=self._add_subject).pack(side="left", padx=5) #, style="Accent.TButton"
        ttk.Button(subject_btn_frame, text="Sửa Môn", command=self._update_subject).pack(side="left", padx=5)
        ttk.Button(subject_btn_frame, text="Xóa Môn", command=self._delete_subject).pack(side="left", padx=5)
        ttk.Button(subject_btn_frame, text="Làm mới", command=self._clear_entries).pack(side="left", padx=5)

        # 2b. Khung Môn tiên quyết
        prereq_frame = ttk.LabelFrame(details_frame_outer, text="Quản lý Môn tiên quyết", padding="10", style='White.TLabelframe')
        prereq_frame.pack(fill="both", expand=True)
        
        ttk.Label(prereq_frame, text="Môn học đang chọn:", style='White.TLabel').pack(anchor="w")
        self.selected_subject_label = ttk.Label(prereq_frame, text="[Chưa chọn môn]", font=self.font_bold, style='White.TLabel')
        self.selected_subject_label.pack(anchor="w", pady=(0, 10))
        
        ttk.Label(prereq_frame, text="Chọn môn TIÊN QUYẾT (cùng khoa):", style='White.TLabel').pack(anchor="w")
        self.prereq_combo = ttk.Combobox(prereq_frame, state="readonly")
        self.prereq_combo.pack(fill="x", pady=5)
        
        prereq_btn_frame = ttk.Frame(prereq_frame, style='White.TFrame')
        prereq_btn_frame.pack(fill="x", pady=5)
        ttk.Button(prereq_btn_frame, text="Thêm Tiên quyết", command=self._add_prerequisite).pack(side="left", padx=5)
        ttk.Button(prereq_btn_frame, text="Xóa Tiên quyết", command=self._delete_prerequisite).pack(side="left", padx=5)

        # Treeview cho các môn tiên quyết của môn đang chọn
        ttk.Label(prereq_frame, text="Danh sách môn tiên quyết:", style='White.TLabel').pack(anchor="w", pady=(10, 5))
        prereq_tree_cols = ("MaMonTQ", "TenMonTQ")
        self.prereq_tree = ttk.Treeview(prereq_frame, columns=prereq_tree_cols, show="headings", height=5)
        self.prereq_tree.pack(fill="both", expand=True)
        self.prereq_tree.heading("MaMonTQ", text="Mã Môn TQ")
        self.prereq_tree.heading("TenMonTQ", text="Tên Môn Tiên Quyết")
        self.prereq_tree.column("MaMonTQ", width=80, anchor="center")
        self.prereq_tree.column("TenMonTQ", width=180, anchor="w")

    def _load_khoa_list_for_filter(self):
        """Tải danh sách khoa cho Admin/GV."""
        khoa_list_data = self.student_manager.get_all_khoas()
        if khoa_list_data:
            khoa_list_data.sort(key=lambda x: x['TenKhoa'])
            ten_khoa_list = [k['TenKhoa'] for k in khoa_list_data]
            self.khoa_data = {k['TenKhoa']: k['MaKhoa'] for k in khoa_list_data}
            
            # Cập nhật combobox nhập liệu (cho Admin)
            self.entry_khoa_combo['values'] = ten_khoa_list
            if ten_khoa_list:
                self.entry_khoa_var.set(ten_khoa_list[0])
            
            # Cập nhật combobox lọc
            if self.role == "Admin":
                self.filter_khoa_combo['values'] = ["-- Tất cả Khoa --"] + ten_khoa_list
                self.filter_khoa_var.set("-- Tất cả Khoa --") # Admin mặc định xem tất cả
            else: # Teacher
                self.filter_khoa_combo['values'] = ten_khoa_list
                # Đặt khoa của GV làm mặc định
                try:
                    gv_ten_khoa = next(ten for ten, ma in self.khoa_data.items() if ma == self.ma_khoa_gv)
                    self.filter_khoa_var.set(gv_ten_khoa)
                except StopIteration:
                     if ten_khoa_list: self.filter_khoa_var.set(ten_khoa_list[0])
            
    def _on_khoa_filter_changed(self, event=None):
        """Khi Admin đổi khoa, lọc lại danh sách môn học."""
        self._load_subjects()
        # Đồng bộ combobox nhập liệu
        selected_filter = self.filter_khoa_var.get()
        if selected_filter != "-- Tất cả Khoa --":
            self.entry_khoa_var.set(selected_filter)
        elif self.entry_khoa_combo['values']:
             self.entry_khoa_var.set(self.entry_khoa_combo['values'][0])

        
    def _get_current_filter_makhoa(self):
        """Lấy MaKhoa đang được lọc (GV hoặc Admin)."""
        if self.role == "Admin":
            selected_ten_khoa = self.filter_khoa_var.get()
            if selected_ten_khoa == "-- Tất cả Khoa --":
                return None # Admin xem tất cả
            return self.khoa_data.get(selected_ten_khoa)
        else:
            return self.ma_khoa_gv # GV chỉ xem khoa của mình

    def _load_subjects(self):
        """Tải danh sách môn học (theo khoa đã lọc) lên Treeview và Combobox."""
        for item in self.subjects_tree.get_children():
            self.subjects_tree.delete(item)
        
        ma_khoa_to_load = self._get_current_filter_makhoa()
        
        # Cập nhật Tiêu đề frame
        if ma_khoa_to_load:
             ten_khoa = self.filter_khoa_var.get()
             self.title_label.config(text=f"Quản lý Môn học - Khoa {ten_khoa}")
        else: # Admin xem tất cả
             self.title_label.config(text="Quản lý Môn học - Tất cả Khoa")
             
        
        subjects = self.student_manager.get_subjects_by_major_and_semester(ma_khoa_to_load, semester=None)
        
        self.subjects_cache = {} # Reset cache
        subject_codes_list = []
        if subjects:
            for s in subjects:
                ma_mon = s.get('MaMon')
                if ma_mon:
                    values = (ma_mon, s.get('TenMon'), s.get('SoTinChi'), s.get('HocKy'), s.get('MaKhoa', ''))
                    self.subjects_tree.insert("", "end", values=values)
                    self.subjects_cache[ma_mon] = (s.get('TenMon'), s.get('SoTinChi'), s.get('HocKy'))
                    subject_codes_list.append(ma_mon)
        
        # Cập nhật combobox môn tiên quyết (chỉ chứa các môn của khoa đang lọc)
        self.prereq_combo['values'] = sorted(subject_codes_list)
        self._clear_entries()

    def _clear_entries(self):
        """Xóa trắng các ô nhập liệu môn học và bỏ chọn."""
        for entry in self.entries.values():
            entry.config(state="normal")
            entry.delete(0, tk.END)
        if self.subjects_tree.focus():
            self.subjects_tree.selection_remove(self.subjects_tree.focus())
        
        # Đặt lại khoa
        if self.role == "Admin":
            selected_filter = self.filter_khoa_var.get()
            if selected_filter != "-- Tất cả Khoa --":
                self.entry_khoa_var.set(selected_filter)
            elif 'values' in self.entry_khoa_combo.keys() and self.entry_khoa_combo['values']:
                 self.entry_khoa_var.set(self.entry_khoa_combo['values'][0])
        
        self.selected_subject_label.config(text="[Chưa chọn môn]")
        self.prereq_combo.set('')
        for item in self.prereq_tree.get_children():
            self.prereq_tree.delete(item)

    def _on_subject_select(self, event=None):
        """Khi chọn một môn học trên Treeview chính."""
        selected_item = self.subjects_tree.focus()
        if not selected_item: return
        values = self.subjects_tree.item(selected_item, "values")
        if not values or len(values) < 5: return
        
        ma_mon, ten_mon, so_tc, hoc_ky, ma_khoa_mon = values[0], values[1], values[2], values[3], values[4]
        
        self.entries["Mã môn:"].config(state="normal")
        self.entries["Mã môn:"].delete(0, tk.END); self.entries["Mã môn:"].insert(0, ma_mon)
        
        self.entries["Tên môn:"].delete(0, tk.END); self.entries["Tên môn:"].insert(0, ten_mon)
        self.entries["Số tín chỉ:"].delete(0, tk.END); self.entries["Số tín chỉ:"].insert(0, str(so_tc))
        self.entries["Học kỳ:"].delete(0, tk.END); self.entries["Học kỳ:"].insert(0, str(hoc_ky))
        
        if self.role == "Admin":
             try:
                ten_khoa_mon = next(ten for ten, ma in self.khoa_data.items() if ma == ma_khoa_mon)
                self.entry_khoa_var.set(ten_khoa_mon)
             except (StopIteration, AttributeError, KeyError):
                self.entry_khoa_var.set('')
        
        self.selected_subject_label.config(text=f"{ma_mon} - {ten_mon}")
        self._load_prerequisites(ma_mon)

    def _load_prerequisites(self, ma_mon):
        """Tải các môn tiên quyết cho môn học được chọn (ma_mon)."""
        for item in self.prereq_tree.get_children():
            self.prereq_tree.delete(item)
            
        prereqs = self.student_manager.get_prerequisites_for_subject(ma_mon)
        if prereqs:
            for p in prereqs:
                values = (p.get('MaMon_TienQuyet'), p.get('TenMon'))
                self.prereq_tree.insert("", "end", values=values)
    
    # --- CRUD Môn học ---
    def _validate_and_get_subject_data(self):
        """Kiểm tra và lấy dữ liệu từ form môn học."""
        try:
            data = {
                "MaMon": self.entries["Mã môn:"].get().strip(),
                "TenMon": self.entries["Tên môn:"].get().strip(),
                "SoTinChi": int(self.entries["Số tín chỉ:"].get().strip()),
                "HocKy": int(self.entries["Học kỳ:"].get().strip())
            }
            
            if self.role == "Admin":
                selected_ten_khoa = self.entry_khoa_var.get()
                data["MaKhoa"] = self.khoa_data.get(selected_ten_khoa)
            else: # Teacher
                data["MaKhoa"] = self.ma_khoa_gv
                
            if not all([data["MaMon"], data["TenMon"], data["MaKhoa"]]):
                 raise ValueError("Mã môn, Tên môn và Khoa không được để trống.")
            if data["SoTinChi"] < 0 or data["HocKy"] < 0:
                 raise ValueError("Số tín chỉ và Học kỳ phải là số dương.")
            return data
        except (ValueError, TypeError) as e:
            messagebox.showerror("Lỗi dữ liệu", f"Dữ liệu không hợp lệ: {e}", parent=self)
            return None

    def _add_subject(self):
        """Thêm môn học mới."""
        data = self._validate_and_get_subject_data()
        if data is None: return
        
        success, message = self.student_manager.add_subject(data)
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self._load_subjects()
        else:
            messagebox.showerror("Lỗi", message, parent=self)

    def _update_subject(self):
        """Cập nhật môn học đã chọn."""
        selected_item = self.subjects_tree.focus()
        if not selected_item:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn một môn học để sửa.", parent=self)
            return
            
        data = self._validate_and_get_subject_data()
        if data is None: return
        
        success, message = self.student_manager.update_subject(data)
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self._load_subjects()
        else:
            messagebox.showerror("Lỗi", message, parent=self)

    def _delete_subject(self):
        """Xóa môn học đã chọn."""
        selected_item = self.subjects_tree.focus()
        if not selected_item:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn một môn học để xóa.", parent=self)
            return
            
        try:
            ma_mon = self.subjects_tree.item(selected_item, "values")[0]
        except IndexError:
             messagebox.showerror("Lỗi", "Không thể lấy Mã Môn từ hàng đã chọn.", parent=self)
             return
             
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa môn '{ma_mon}'?\n(Việc này sẽ xóa tất cả ĐIỂM và ĐIỀU KIỆN TIÊN QUYẾT liên quan đến môn này!)", parent=self, icon='warning'):
            success, message = self.student_manager.delete_subject(ma_mon)
            if success:
                messagebox.showinfo("Thành công", message, parent=self)
                self._load_subjects()
            else:
                messagebox.showerror("Lỗi", message, parent=self)
                
    # --- CRUD Môn tiên quyết ---
    def _add_prerequisite(self):
        """Thêm môn tiên quyết cho môn học đang chọn."""
        selected_item = self.subjects_tree.focus()
        if not selected_item:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn môn học chính (bên trái) trước.", parent=self)
            return
            
        try:
            ma_mon_chinh = self.subjects_tree.item(selected_item, "values")[0]
        except IndexError:
             messagebox.showerror("Lỗi", "Không thể lấy Mã Môn từ hàng đã chọn.", parent=self)
             return
             
        ma_mon_tien_quyet = self.prereq_combo.get()
        if not ma_mon_tien_quyet:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn một môn tiên quyết từ danh sách.", parent=self)
            return
            
        if ma_mon_chinh == ma_mon_tien_quyet:
             messagebox.showerror("Lỗi logic", "Môn học không thể là tiên quyết của chính nó.", parent=self)
             return
             
        success, message = self.student_manager.add_prerequisite(ma_mon_chinh, ma_mon_tien_quyet)
        if success:
             messagebox.showinfo("Thành công", message, parent=self)
             self._load_prerequisites(ma_mon_chinh)
        else:
             messagebox.showerror("Lỗi", message, parent=self)
             
    def _delete_prerequisite(self):
        """Xóa môn tiên quyết đã chọn."""
        selected_main_item = self.subjects_tree.focus()
        selected_prereq_item = self.prereq_tree.focus()
        
        if not selected_main_item:
             messagebox.showwarning("Chưa chọn", "Vui lòng chọn môn học chính (bên trái).", parent=self)
             return
        if not selected_prereq_item:
             messagebox.showwarning("Chưa chọn", "Vui lòng chọn một môn tiên quyết (bên phải) để xóa.", parent=self)
             return
             
        try:
            ma_mon_chinh = self.subjects_tree.item(selected_main_item, "values")[0]
            ma_mon_tien_quyet = self.prereq_tree.item(selected_prereq_item, "values")[0]
        except IndexError:
             messagebox.showerror("Lỗi", "Không thể lấy thông tin môn học đã chọn.", parent=self)
             return
             
        if messagebox.askyesno("Xác nhận", f"Xóa '{ma_mon_tien_quyet}' khỏi danh sách tiên quyết của '{ma_mon_chinh}'?", parent=self):
            success, message = self.student_manager.delete_prerequisite(ma_mon_chinh, ma_mon_tien_quyet)
            if success:
                messagebox.showinfo("Thành công", message, parent=self)
                self._load_prerequisites(ma_mon_chinh)
            else:
                 messagebox.showerror("Lỗi", message, parent=self)