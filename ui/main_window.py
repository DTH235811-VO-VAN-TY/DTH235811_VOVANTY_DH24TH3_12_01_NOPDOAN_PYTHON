import tkinter as tk
from tkinter import ttk, messagebox
import datetime
# Import các lớp cần thiết
# SỬA: Bỏ import Toplevel
# from ui.grade_entry_window import EnterGradesDetailWindow 
from core.student_manager import StudentManager # Cần StudentManager

# Sửa lỗi: Kế thừa trực tiếp từ ttk.Frame
class StudentManagementWindow(ttk.Frame):
    """
    Frame Quản lý Sinh viên, được nhúng vào AppShell.
    SỬA: Cập nhật hàm _open_grade_entry_window để điều hướng frame.
    """
    def __init__(self, master, db_connector, role, controller, ma_khoa_gv, **kwargs):
        super().__init__(master, **kwargs) # Gọi __init__ của ttk.Frame
        
        # Thiết lập các thuộc tính
        self.master = master # master bây giờ là content_frame
        self.db_connector = db_connector
        self.student_manager = StudentManager(self.db_connector)
        self.role = role
        self.controller = controller
        self.ma_khoa_gv = ma_khoa_gv # Mã khoa của GV (hoặc None nếu là Admin)
        
        # Cấu hình style cho Frame (nền trắng)
        self.config(style='White.TFrame')

        self.khoa_data = {} # Để lưu {TenKhoa: MaKhoa}
        
        self._create_widgets()
        self._load_khoa_list() # Tải danh sách khoa
        self._apply_role_permissions() # Áp dụng quyền
        self._load_data() # Tải dữ liệu ban đầu

    def _create_widgets(self):
        # Frame này đã là main_content_frame
        
        # --- Khung nhập liệu (Input Frame) ---
        input_frame = ttk.LabelFrame(self, text="Thông tin sinh viên", padding="10", style='White.TLabelframe')
        input_frame.pack(pady=10, padx=10, fill="x")

        self.entries = {} # Khởi tạo dict entry

        # Hàng 1
        ttk.Label(input_frame, text="Mã SV:", style='White.TLabel').grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.ma_sv_entry = ttk.Entry(input_frame, width=25)
        self.ma_sv_entry.grid(row=0, column=1, sticky="w", pady=5, padx=5)
        self.entries["Mã SV"] = self.ma_sv_entry # Key không có :

        ttk.Label(input_frame, text="Họ và tên:", style='White.TLabel').grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.ho_ten_entry = ttk.Entry(input_frame, width=25)
        self.ho_ten_entry.grid(row=0, column=3, sticky="w", pady=5, padx=5)
        self.entries["Họ và tên"] = self.ho_ten_entry # Key không có :
        
        ttk.Label(input_frame, text="Lớp:", style='White.TLabel').grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.lop_entry = ttk.Entry(input_frame, width=25)
        self.lop_entry.grid(row=0, column=5, sticky="w", pady=5, padx=5)
        self.entries["Lớp"] = self.lop_entry # Key không có :

        # Hàng 2
        ttk.Label(input_frame, text="Ngày sinh (DD/MM/YYYY):", style='White.TLabel').grid(row=1, column=0, sticky="w", pady=5)
        self.ngay_sinh_entry = ttk.Entry(input_frame, width=25)
        self.ngay_sinh_entry.grid(row=1, column=1, sticky="w", pady=5, padx=5)
        self.entries["Ngày sinh (DD/MM/YYYY)"] = self.ngay_sinh_entry # Key không có :

        ttk.Label(input_frame, text="Địa chỉ:", style='White.TLabel').grid(row=1, column=2, sticky="w", pady=5, padx=5)
        self.dia_chi_entry = ttk.Entry(input_frame, width=25)
        self.dia_chi_entry.grid(row=1, column=3, sticky="w", pady=5, padx=5)
        self.entries["Địa chỉ"] = self.dia_chi_entry # Key không có :
        
        ttk.Label(input_frame, text="Giới tính:", style='White.TLabel').grid(row=1, column=4, sticky="w", pady=5, padx=5)
        self.gender_var = tk.StringVar(value="Nam")
        self.gender_frame = ttk.Frame(input_frame, style='White.TFrame')
        self.gender_frame.grid(row=1, column=5, sticky="w", padx=5, pady=5)
        ttk.Radiobutton(self.gender_frame, text="Nam", variable=self.gender_var, value="Nam", style='White.TRadiobutton').pack(side="left")
        ttk.Radiobutton(self.gender_frame, text="Nữ", variable=self.gender_var, value="Nữ", style='White.TRadiobutton').pack(side="left", padx=5)

        # Hàng 3: Khoa (Combobox)
        ttk.Label(input_frame, text="Khoa:", style='White.TLabel').grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.khoa_var = tk.StringVar()
        self.khoa_combo = ttk.Combobox(input_frame, textvariable=self.khoa_var, state="readonly", width=23)
        self.khoa_combo.grid(row=2, column=1, sticky="w", pady=5, padx=5)
        
        # --- Nút chức năng ---
        button_frame = ttk.Frame(input_frame, style='White.TFrame')
        button_frame.grid(row=3, column=0, columnspan=6, pady=10)

        self.btn_add = ttk.Button(button_frame, text="Thêm SV", command=self._add_student)#, style="Accent.TButton")
        self.btn_add.pack(side="left", padx=5)
        self.btn_update = ttk.Button(button_frame, text="Sửa SV", command=self._update_student)
        self.btn_update.pack(side="left", padx=5)
        self.btn_delete = ttk.Button(button_frame, text="Xóa SV", command=self._delete_student)
        self.btn_delete.pack(side="left", padx=5)
        self.btn_clear = ttk.Button(button_frame, text="Làm mới Form", command=self._clear_entries)
        self.btn_clear.pack(side="left", padx=5)
        self.btn_enter_grade = ttk.Button(button_frame, text="Nhập điểm", command=self._open_grade_entry_window)
        self.btn_enter_grade.pack(side="left", padx=5)
        
        # --- Khung Tìm kiếm ---
        search_frame = ttk.LabelFrame(self, text="Tìm kiếm", padding="10", style='White.TLabelframe')
        search_frame.pack(pady=(0, 5), padx=10, fill="x")

        # Combobox Lọc Khoa (Chỉ Admin mới thấy và dùng được)
        self.filter_khoa_label = ttk.Label(search_frame, text="Khoa đang xem:", style='White.TLabel')
        self.filter_khoa_var = tk.StringVar()
        self.filter_khoa_combo = ttk.Combobox(search_frame, textvariable=self.filter_khoa_var, state="readonly", width=20)
        self.filter_khoa_combo.bind("<<ComboboxSelected>>", self._on_khoa_filter_changed)
        
        if self.role == "Admin":
            self.filter_khoa_label.pack(side="left", padx=(0, 5))
            self.filter_khoa_combo.pack(side="left", padx=5)
        else: # GV
             self.filter_khoa_label.pack(side="left", padx=(0, 5))
             self.filter_khoa_combo.config(state="disabled") 
             self.filter_khoa_combo.pack(side="left", padx=5)


        ttk.Label(search_frame, text="Tìm theo:", style='White.TLabel').pack(side="left", padx=(15, 5))
        self.search_by_var = tk.StringVar()
        self.search_by_combo = ttk.Combobox(search_frame, textvariable=self.search_by_var,
                                            values=["Mã SV", "Họ và tên", "Lớp", "Địa chỉ"],
                                            state="readonly", width=15)
        self.search_by_combo.current(0)
        self.search_by_combo.pack(side="left", padx=5)

        ttk.Label(search_frame, text="Từ khóa:", style='White.TLabel').pack(side="left", padx=(10, 5))
        self.search_keyword_entry = ttk.Entry(search_frame, width=30)
        self.search_keyword_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.search_keyword_entry.bind("<Return>", self._search_students)

        search_button = ttk.Button(search_frame, text="Tìm kiếm", command=self._search_students)
        search_button.pack(side="left", padx=5)

        show_all_button = ttk.Button(search_frame, text="Hiển thị tất cả", command=self.load_data_no_search)
        show_all_button.pack(side="left", padx=5)

        # --- Treeview hiển thị danh sách sinh viên ---
        display_frame = ttk.LabelFrame(self, text="Danh sách sinh viên", padding="10", style='White.TLabelframe')
        display_frame.pack(pady=(0,10), padx=10, fill="both", expand=True)

        columns = ("MaSV", "HoTen", "GioiTinh", "NgaySinh", "DiaChi", "Lop", "TenKhoa")
        self.tree = ttk.Treeview(display_frame, columns=columns, show="headings")
        headings = ["Mã SV", "Họ Tên", "Giới Tính", "Ngày Sinh", "Địa Chỉ", "Lớp", "Khoa"]
        widths = [100, 200, 80, 100, 200, 100, 150]
        for col, head, w in zip(columns, headings, widths):
            self.tree.heading(col, text=head, anchor=tk.CENTER)
            anchor = "w" if col in ["HoTen", "DiaChi", "Lop", "TenKhoa"] else "center"
            self.tree.column(col, width=w, anchor=anchor)

        vsb = ttk.Scrollbar(display_frame, orient="vertical", command=self.tree.yview)
        vsb.pack(side="right", fill="y")
        hsb = ttk.Scrollbar(display_frame, orient="horizontal", command=self.tree.xview)
        hsb.pack(side="bottom", fill="x")
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.pack(expand=True, fill="both")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    def _load_khoa_list(self):
        """Tải danh sách khoa vào combobox lọc và combobox nhập liệu."""
        khoa_list_data = self.student_manager.get_all_khoas()
        if khoa_list_data:
            khoa_list_data.sort(key=lambda x: x['TenKhoa'])
            ten_khoa_list = [k['TenKhoa'] for k in khoa_list_data]
            self.khoa_data = {k['TenKhoa']: k['MaKhoa'] for k in khoa_list_data}
            
            self.khoa_combo['values'] = ten_khoa_list
            self.filter_khoa_combo['values'] = ["-- Tất cả Khoa --"] + ten_khoa_list if self.role == "Admin" else ten_khoa_list
            
            default_ten_khoa = ""
            if self.role == "Admin":
                default_ten_khoa = "-- Tất cả Khoa --"
            else: # Teacher
                try:
                    default_ten_khoa = next(ten for ten, ma in self.khoa_data.items() if ma == self.ma_khoa_gv)
                except StopIteration:
                     default_ten_khoa = ten_khoa_list[0] if ten_khoa_list else ""
            
            self.filter_khoa_var.set(default_ten_khoa)
            # Đặt giá trị mặc định cho combobox nhập liệu
            if self.role == "Admin" and ten_khoa_list:
                self.khoa_var.set(ten_khoa_list[0])
            else:
                self.khoa_var.set(default_ten_khoa)


    def _apply_role_permissions(self):
        """Áp dụng quyền dựa trên vai trò."""
        if self.role == "Admin":
            self.khoa_combo.config(state="readonly")
            self.filter_khoa_combo.config(state="readonly")
        
        elif self.role == "Teacher":
             self.khoa_combo.config(state="disabled")
             self.filter_khoa_combo.config(state="disabled")
             try:
                gv_ten_khoa = next(ten for ten, ma in self.khoa_data.items() if ma == self.ma_khoa_gv)
                self.khoa_var.set(gv_ten_khoa)
                self.filter_khoa_var.set(gv_ten_khoa)
             except (StopIteration, AttributeError, KeyError):
                pass
            
    def _on_khoa_filter_changed(self, event=None):
        """Khi GV/Admin đổi khoa trên combobox lọc, tải lại danh sách SV."""
        self._load_data(clear_search=True)
        if self.role == "Admin":
            selected_filter = self.filter_khoa_var.get()
            if selected_filter != "-- Tất cả Khoa --":
                self.khoa_var.set(selected_filter)
            elif 'values' in self.khoa_combo.keys() and self.khoa_combo['values']:
                 self.khoa_var.set(self.khoa_combo['values'][0])


    def load_data_no_search(self):
        """Hàm riêng cho nút 'Hiển thị tất cả'."""
        self._load_data(clear_search=True)

    def _load_data(self, search_by=None, keyword=None, clear_search=False):
        """Tải danh sách sinh viên (lọc theo KHOA và từ khóa) lên Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        selected_ten_khoa = self.filter_khoa_var.get()
        ma_khoa_to_load = None
        if self.role == "Admin":
            if selected_ten_khoa != "-- Tất cả Khoa --":
                ma_khoa_to_load = self.khoa_data.get(selected_ten_khoa)
        else: # Teacher
            ma_khoa_to_load = self.ma_khoa_gv

        if not ma_khoa_to_load and self.role == "Teacher":
             print(f"Lỗi: GV (Khoa {self.ma_khoa_gv}) không có MaKhoa hợp lệ.")
             return
            
        students_data = self.student_manager.get_all_students_info_by_khoa(
            ma_khoa_to_load, search_by=search_by, keyword=keyword
        )
        if students_data:
            for student in students_data:
                values = (
                    student.get("MaSV", ""), student.get("HoTen", ""), student.get("GioiTinh", ""),
                    student.get("NgaySinh", ""), student.get("DiaChi", ""), student.get("Lop", ""),
                    student.get("TenKhoa", "")
                )
                self.tree.insert("", "end", values=values)
        
        self._clear_entries()
        if clear_search:
             if hasattr(self, 'search_keyword_entry'): self.search_keyword_entry.delete(0, tk.END)
             if hasattr(self, 'search_by_combo'): self.search_by_combo.current(0)


    def _search_students(self, event=None):
        """Thực hiện tìm kiếm dựa trên tiêu chí, từ khóa VÀ KHOA đang chọn."""
        search_by_display = self.search_by_var.get()
        keyword = self.search_keyword_entry.get().strip()
        
        if not search_by_display:
            messagebox.showerror("Lỗi", "Tiêu chí tìm kiếm không hợp lệ.", parent=self)
            return
        if not keyword:
             messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập từ khóa tìm kiếm.", parent=self)
             return

        self._load_data(search_by=search_by_display, keyword=keyword, clear_search=False)


    def _on_tree_select(self, event):
        """Hiển thị thông tin sinh viên được chọn lên form."""
        selected_item = self.tree.focus()
        if not selected_item: return
        values = self.tree.item(selected_item, "values")
        if not values or len(values) < 7: return

        try:
            # SỬA LỖI: Dùng key không có dấu hai chấm
            self.entries["Mã SV"].delete(0, tk.END); self.entries["Mã SV"].insert(0, values[0])
            self.entries["Họ và tên"].delete(0, tk.END); self.entries["Họ và tên"].insert(0, values[1])
            self.gender_var.set(values[2])
            self.entries["Ngày sinh (DD/MM/YYYY)"].delete(0, tk.END); self.entries["Ngày sinh (DD/MM/YYYY)"].insert(0, values[3])
            self.entries["Địa chỉ"].delete(0, tk.END); self.entries["Địa chỉ"].insert(0, values[4])
            self.entries["Lớp"].delete(0, tk.END); self.entries["Lớp"].insert(0, values[5])
            self.khoa_var.set(values[6]) # values[6] là TenKhoa
        except (IndexError, tk.TclError) as e:
             print(f"Lỗi khi điền form: {e}")


    def _clear_entries(self):
        """Xóa trắng các trường nhập liệu thông tin sinh viên."""
        if self.role == "Student": return
        for entry in self.entries.values():
             if entry: entry.config(state='normal')
        for entry in self.entries.values():
            if entry: entry.delete(0, tk.END)
        self.gender_var.set("Nam")
        
        self.khoa_var.set(self.filter_khoa_var.get())
        if self.role == "Admin" and self.filter_khoa_var.get() == "-- Tất cả Khoa --":
             if 'values' in self.khoa_combo.keys() and self.khoa_combo['values']:
                 self.khoa_var.set(self.khoa_combo['values'][0])
             else: self.khoa_var.set('')

        if self.tree.focus():
            self.tree.selection_remove(self.tree.focus())

    def _get_data_from_form(self):
        """Lấy dữ liệu từ form thông tin sinh viên."""
        # SỬA LỖI: Dùng key không có dấu hai chấm
        data = {
            "MaSV": self.entries["Mã SV"].get().strip(),
            "HoTen": self.entries["Họ và tên"].get().strip(),
            "NgaySinh": self.entries["Ngày sinh (DD/MM/YYYY)"].get().strip(),
            "Lop": self.entries["Lớp"].get().strip(),
            "DiaChi": self.entries["Địa chỉ"].get().strip(),
            "GioiTinh": self.gender_var.get()
        }
        selected_ten_khoa = self.khoa_var.get()
        data["MaKhoa"] = self.khoa_data.get(selected_ten_khoa)
        
        return data

    def _add_student(self):
        """Xử lý thêm sinh viên mới."""
        data = self._get_data_from_form()
        if not all([data["MaSV"], data["HoTen"], data["Lop"], data["MaKhoa"]]):
            messagebox.showerror("Thiếu thông tin", "Mã SV, Họ và tên, Lớp và Khoa không được để trống.", parent=self)
            return
        success, message = self.student_manager.add_student(data)
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self._load_data(clear_search=True)
            self._clear_entries()
        else: messagebox.showerror("Lỗi", message, parent=self)

    def _update_student(self):
        """Xử lý cập nhật thông tin sinh viên."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn sinh viên để sửa.", parent=self); return
        try: current_ma_sv = self.tree.item(selected_item, "values")[0]
        except IndexError: messagebox.showerror("Lỗi", "Không thể lấy Mã SV.", parent=self); return
        
        data = self._get_data_from_form()
        if not all([data["MaSV"], data["HoTen"], data["Lop"], data["MaKhoa"]]):
            messagebox.showerror("Thiếu thông tin", "Mã SV, Họ và tên, Lớp và Khoa không được để trống.", parent=self)
            return
        if data["MaSV"] != current_ma_sv:
             messagebox.showerror("Lỗi", "Không được phép thay đổi Mã sinh viên.", parent=self)
             self.entries["Mã SV"].delete(0, tk.END)
             self.entries["Mã SV"].insert(0, current_ma_sv)
             return
             
        success, message = self.student_manager.update_student(data)
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self._load_data(clear_search=True)
            self._clear_entries()
        else: messagebox.showerror("Lỗi", message, parent=self)

    def _delete_student(self):
        """Xử lý xóa sinh viên."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn sinh viên để xóa.", parent=self); return
        try: ma_sv = self.tree.item(selected_item, "values")[0]
        except IndexError: messagebox.showerror("Lỗi", "Không thể lấy Mã SV.", parent=self); return
        
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa sinh viên {ma_sv} và toàn bộ điểm, tài khoản của họ?", parent=self):
            success, message = self.student_manager.delete_student(ma_sv)
            if success:
                messagebox.showinfo("Thành công", message, parent=self)
                self._load_data(clear_search=True)
                self._clear_entries()
            else: messagebox.showerror("Lỗi", message, parent=self)

    def _open_grade_entry_window(self):
        """
        SỬA: Điều hướng đến frame nhập điểm thay vì mở Toplevel.
        """
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Chưa chọn sinh viên", "Vui lòng chọn một sinh viên trong danh sách để nhập điểm.", parent=self)
            return
            
        student_data = self.tree.item(selected_item, "values")
        if not student_data or len(student_data) < 7:
             messagebox.showerror("Lỗi", "Không thể lấy đủ thông tin sinh viên từ hàng đã chọn.", parent=self)
             return
        
        ma_sv, ho_ten, lop = student_data[0], student_data[1], student_data[5]
        ten_khoa = student_data[6]
        ma_khoa = self.khoa_data.get(ten_khoa)

        if not ma_khoa:
             messagebox.showerror("Lỗi", f"Không thể xác định Mã Khoa cho sinh viên '{ma_sv}'.", parent=self)
             return
             
        print(f"[ManageStudents] Yêu cầu nhập điểm cho: {ma_sv}, {ho_ten}, {lop}, {ma_khoa}")
        
        # SỬA: Gọi hàm điều hướng của controller
        # (Bỏ toàn bộ code Toplevel, win_key, protocol...)
        self.controller.navigate_to_grade_entry(ma_sv, ho_ten, lop, ma_khoa)