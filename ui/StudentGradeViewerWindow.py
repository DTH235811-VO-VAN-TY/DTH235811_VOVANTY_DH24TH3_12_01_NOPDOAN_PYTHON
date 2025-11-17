import tkinter as tk
from tkinter import ttk, messagebox, filedialog # SỬA: Thêm filedialog
# Sửa: Không kế thừa từ BaseWindow nữa
# from ui.base_window import BaseWindow 
from core.student_manager import StudentManager # Import manager
import collections # Import collections để nhóm theo học kỳ

# SỬA: Thêm import để hỗ trợ Xuất Excel
try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("Cảnh báo: Thư viện 'openpyxl' chưa được cài đặt. Chức năng Xuất Excel sẽ bị vô hiệu hóa.")
    print("Chạy lệnh: pip install openpyxl")

# Sửa: Kế thừa từ ttk.Frame
class StudentGradeViewerWindow(ttk.Frame):
    """
    Cửa sổ CHỈ ĐỌC (Read-only) dành cho Sinh viên xem bảng điểm.
    Được nhúng vào AppShell.
    Hiển thị thông tin cá nhân và bảng điểm chi tiết theo từng học kỳ.
    Tính toán tín chỉ ĐẠT và GPA tích lũy.
    Sửa lỗi cuộn chuột.
    """
    def __init__(self, master, db_connector, controller, ma_sv, **kwargs):
        super().__init__(master, **kwargs) # Gọi __init__ của ttk.Frame
        
        self.master = master
        self.db_connector = db_connector
        self.controller = controller
        self.ma_sv = ma_sv
        self.student_manager = StudentManager(db_connector)
        
        self.student_info = self.student_manager.get_student_details(self.ma_sv)
        
        if not self.student_info:
            messagebox.showerror("Lỗi", "Không thể tải thông tin sinh viên.", parent=master)
            # Không destroy() master, chỉ không hiển thị gì
            return

        self.ho_ten = self.student_info.get('HoTen', 'N/A')
        self.lop = self.student_info.get('Lop', 'N/A')
        self.ma_khoa = self.student_info.get('MaKhoa', 'N/A')
        self.ten_khoa = self.student_info.get('TenKhoa', 'N/A')

        # Sửa: Không gọi super() của BaseWindow
        
        self.all_grades_data = [] # Lưu trữ toàn bộ điểm
        self.grades_by_semester = collections.OrderedDict() # SỬA: Thêm dòng này
        self.diem_dat_mon_hoc_he4 = 1.0 # Ngưỡng điểm ĐẠT (hệ 4) là 1.0 (Điểm D)

        self.config(style='White.TFrame') # Đảm bảo nền Frame là trắng

        self._create_widgets()
        self._load_and_display_data()

    def _create_widgets(self):
        # Frame chính
        # Sửa: 'self' chính là main_frame
        
        # Tạo Canvas và Scrollbar
        self.canvas = tk.Canvas(self, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        
        # Frame chứa nội dung (sẽ được cuộn)
        self.scrollable_frame = ttk.Frame(self.canvas, padding="15", style='White.TFrame')

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # --- Thêm sự kiện cuộn chuột ---
        # Bind vào Frame chính (self) và Canvas
        self.bind_all("<MouseWheel>", self._on_mouse_wheel, add="+")
        self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel, add="+")
        self.scrollable_frame.bind_all("<MouseWheel>", self._on_mouse_wheel, add="+")


        # --- Bắt đầu thêm nội dung vào self.scrollable_frame ---
        # (Style đã được định nghĩa trong main.py)

        # 1. Khung Thông tin sinh viên
        info_frame = ttk.LabelFrame(self.scrollable_frame, text="Thông tin sinh viên", padding="10", style='White.TLabelframe')
        info_frame.pack(fill="x", expand=True, pady=5)
        
        info_left_frame = ttk.Frame(info_frame, style='White.TFrame')
        info_left_frame.pack(side="left", fill="x", expand=True, padx=5)
        
        info_right_frame = ttk.Frame(info_frame, style='White.TFrame')
        info_right_frame.pack(side="left", fill="x", expand=True, padx=5)

        # Cột trái
        ttk.Label(info_left_frame, text="Mã sinh viên:", style='White.TLabel').grid(row=0, column=0, sticky="w", pady=2)
        ttk.Label(info_left_frame, text=self.student_info.get('MaSV', 'N/A'), font=('Segoe UI', 10, 'bold'), style='White.TLabel').grid(row=0, column=1, sticky="w", padx=5)
        ttk.Label(info_left_frame, text="Tên sinh viên:", style='White.TLabel').grid(row=1, column=0, sticky="w", pady=2)
        ttk.Label(info_left_frame, text=self.student_info.get('HoTen', 'N/A'), font=('Segoe UI', 10, 'bold'), style='White.TLabel').grid(row=1, column=1, sticky="w", padx=5)
        ttk.Label(info_left_frame, text="Ngày sinh:", style='White.TLabel').grid(row=2, column=0, sticky="w", pady=2)
        ttk.Label(info_left_frame, text=self.student_info.get('NgaySinh', 'N/A'), style='White.TLabel').grid(row=2, column=1, sticky="w", padx=5)
        ttk.Label(info_left_frame, text="Giới tính:", style='White.TLabel').grid(row=3, column=0, sticky="w", pady=2)
        ttk.Label(info_left_frame, text=self.student_info.get('GioiTinh', 'N/A'), style='White.TLabel').grid(row=3, column=1, sticky="w", padx=5)
        
        # Cột phải
        ttk.Label(info_right_frame, text="Lớp:", style='White.TLabel').grid(row=0, column=0, sticky="w", pady=2)
        ttk.Label(info_right_frame, text=self.student_info.get('Lop', 'N/A'), style='White.TLabel').grid(row=0, column=1, sticky="w", padx=5)
        ttk.Label(info_right_frame, text="Khoa:", style='White.TLabel').grid(row=1, column=0, sticky="w", pady=2)
        ttk.Label(info_right_frame, text=self.student_info.get('TenKhoa', 'N/A'), font=('Segoe UI', 10, 'bold'), style='White.TLabel').grid(row=1, column=1, sticky="w", padx=5)
        
        # SỬA: Thêm nút Xuất Excel
        excel_state = "normal" if OPENPYXL_AVAILABLE else "disabled"
        self.btn_excel = ttk.Button(info_right_frame, text="Xuất Bảng điểm (Excel)", 
                                      command=self._export_to_excel, 
                                     # style="Accent.TButton", # Dùng style xanh
                                      state=excel_state)
        self.btn_excel.grid(row=3, column=0, columnspan=2, sticky="w", padx=5, pady=10)
        
        if not OPENPYXL_AVAILABLE:
            ttk.Label(info_right_frame, text="(Cần 'pip install openpyxl')", 
                      foreground="red", style='White.TLabel').grid(row=4, column=0, columnspan=2, sticky="w", padx=5)

        # --- Khung chứa các Học kỳ ---
        self.semesters_frame = ttk.Frame(self.scrollable_frame, style='White.TFrame')
        self.semesters_frame.pack(fill="x", expand=True, pady=10)
        
        # --- Khung Tóm tắt Toàn khóa ---
        ttk.Separator(self.scrollable_frame, orient='horizontal').pack(fill='x', pady=10)
        summary_frame = ttk.LabelFrame(self.scrollable_frame, text="TỔNG KẾT TOÀN KHÓA", padding="10", style='White.TLabelframe')
        summary_frame.pack(fill="x", expand=True, pady=5)
        
        self.summary_labels = {}
        summary_fields = [
            "Điểm TB tích lũy (Hệ 10):",
            "Điểm TB tích lũy (Hệ 4):",
            "Tổng số tín chỉ đã học:",
            "Tổng số tín chỉ ĐẠT (>= 1.0):",
            "Xếp loại toàn khóa:"
        ]
        for i, field in enumerate(summary_fields):
            lbl_name = ttk.Label(summary_frame, text=field, font=('Segoe UI', 10, 'bold'), style='White.TLabel')
            lbl_name.grid(row=i, column=0, sticky="w", padx=5, pady=2)
            lbl_value = ttk.Label(summary_frame, text="N/A", font=('Segoe UI', 10), style='White.TLabel')
            lbl_value.grid(row=i, column=1, sticky="w", padx=5, pady=2)
            self.summary_labels[field] = lbl_value
            
        summary_frame.columnconfigure(1, weight=1)

    def _on_mouse_wheel(self, event):
        """Cho phép cuộn Canvas bằng con lăn chuột."""
        try:
            # Kiểm tra xem con trỏ chuột có nằm trên canvas này không
            # (Tránh ảnh hưởng đến các Treeview con)
            # Cách đơn giản: Cứ cuộn canvas chính
            if event.delta: # Windows/macOS
                self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            else: # Linux
                if event.num == 5:
                    self.canvas.yview_scroll(1, "units")
                elif event.num == 4:
                    self.canvas.yview_scroll(-1, "units")
        except tk.TclError:
            pass # Lỗi có thể xảy ra nếu cuộn khi cửa sổ đang đóng

    def _load_and_display_data(self):
        """Tải toàn bộ dữ liệu môn học/điểm và hiển thị theo học kỳ."""
        
        self.all_grades_data = self.student_manager.get_full_grade_report(self.ma_sv, self.ma_khoa)
        
        if self.all_grades_data is None:
            messagebox.showerror("Lỗi", "Không thể tải dữ liệu điểm.", parent=self.master)
            return
            
        # SỬA: Dùng self.grades_by_semester
        self.grades_by_semester.clear()
        if self.all_grades_data:
            all_semesters = sorted(list(set(row.get('HocKy') for row in self.all_grades_data if row.get('HocKy') is not None)))
            for semester in all_semesters:
                self.grades_by_semester[semester] = []
            for row in self.all_grades_data:
                semester = row.get('HocKy')
                if semester in self.grades_by_semester:
                    self.grades_by_semester[semester].append(row)
        
        print(f"[Viewer] Đã nhóm được {len(self.grades_by_semester)} học kỳ.")

        for widget in self.semesters_frame.winfo_children():
            widget.destroy()
            
        # SỬA: Dùng self.grades_by_semester
        for semester, grades in self.grades_by_semester.items():
            self._create_semester_widgets(self.semesters_frame, semester, grades)

        self._calculate_cumulative_summary()
        
        # Bind lại sự kiện cuộn chuột cho các widget con mới
        self.scrollable_frame.bind_all("<MouseWheel>", self._on_mouse_wheel)

    def _create_semester_widgets(self, parent_frame, semester, grades_in_semester):
        """Tạo Treeview và Tóm tắt cho một học kỳ."""
        
        semester_frame = ttk.LabelFrame(parent_frame, text=f"Học kỳ {semester}", padding="10", style='White.TLabelframe')
        semester_frame.pack(fill="x", expand=True, pady=10)
        
        # --- Treeview cho học kỳ ---
        columns = ("STT", "MaMon", "TenMon", "SoTC", "DiemQT", "DiemThi", "DiemTK10", "DiemTK4", "DiemChu")
        tree = ttk.Treeview(semester_frame, columns=columns, show="headings", height=len(grades_in_semester))
        
        headings = {"STT": "STT", "MaMon": "Mã Môn", "TenMon": "Tên Môn học", "SoTC": "Số TC", "DiemQT": "Điểm QT", "DiemThi": "Điểm Thi", "DiemTK10": "TK (10)", "DiemTK4": "TK (4)", "DiemChu": "Điểm Chữ"}
        widths = {"STT": 40, "MaMon": 80, "TenMon": 300, "SoTC": 50, "DiemQT": 70, "DiemThi": 70, "DiemTK10": 70, "DiemTK4": 70, "DiemChu": 70}
        
        for col, text in headings.items():
            tree.heading(col, text=text, anchor=tk.CENTER)
            tree.column(col, width=widths[col], anchor="w" if col == "TenMon" else "center")
        
        tree.pack(fill="x", expand=True)

        # --- Điền dữ liệu vào Treeview học kỳ ---
       # total_credits_semester_passed = 0 # Tín chỉ ĐẠT (>= 2.0)
        #total_credits_semester_learned = 0 # Tín chỉ đã học (có điểm)
        # Code MỚI (đã sửa):
        total_credits_passed_semester = 0 # Tín chỉ ĐẠT (>= 2.0)
        total_credits_semester_learned = 0 # Tín chỉ đã học (có điểm)

        weighted_sum_10_semester = 0.0
        weighted_sum_4_semester = 0.0
        subjects_with_grades_count = 0
        
        # Đếm số môn dự kiến trong kỳ này
        subjects_in_semester_count = len(grades_in_semester) 

        for i, row in enumerate(grades_in_semester):
            stt = i + 1
            diem_qt = row.get("DiemQuaTrinh")
            diem_thi = row.get("DiemThi")
            so_tc = row.get("SoTinChi")
            
            so_tc_int = 0
            if so_tc is not None:
                try: so_tc_int = int(so_tc)
                except (ValueError, TypeError): pass
            
            diem_tk10, diem_tk4, diem_chu = self.student_manager.calculate_final_grade(diem_qt, diem_thi)
            
            if diem_tk4 is not None: # Nếu môn này có điểm
                total_credits_semester_learned += so_tc_int # Tính tổng TC đã học
                subjects_with_grades_count += 1
                if diem_tk10 is not None:
                    weighted_sum_10_semester += diem_tk10 * so_tc_int
                weighted_sum_4_semester += diem_tk4 * so_tc_int
                
                # Cập nhật logic: Tính tín chỉ ĐẠT (hệ 4 >= 1.0 (điểm D) mới là ĐẠT)
                if diem_tk4 >= self.diem_dat_mon_hoc_he4: # Nếu >= 1.0 (Loại D)
                    total_credits_passed_semester += so_tc_int
            
            values = (
                stt, row.get("MaMon", ""), row.get("TenMon", ""),
                so_tc_int if so_tc_int > 0 else "",
                diem_qt if diem_qt is not None else "",
                diem_thi if diem_thi is not None else "",
                diem_tk10 if diem_tk10 is not None else "",
                diem_tk4 if diem_tk4 is not None else "",
                diem_chu
            )
            tree.insert("", "end", values=values, tags=('readonly',))
        
        tree.tag_configure('readonly', background='white')
        tree.bind("<<TreeviewSelect>>", lambda e: "break")

        # --- Khung tóm tắt cho học kỳ ---
        summary_semester_frame = ttk.Frame(semester_frame, padding=(0, 5, 0, 5), style='White.TFrame')
        summary_semester_frame.pack(fill="x", expand=True, pady=5)
        
        gpa_10_semester = round(weighted_sum_10_semester / total_credits_semester_learned, 2) if total_credits_semester_learned > 0 else None
        gpa_4_semester = round(weighted_sum_4_semester / total_credits_semester_learned, 2) if total_credits_semester_learned > 0 else None
        
        # Sửa logic: Đặt ngưỡng cứng là 5 môn theo yêu cầu
        MIN_SUBJECTS_FOR_GPA = 5
        
        classification_semester = "Chưa xếp loại"
        if subjects_with_grades_count >= MIN_SUBJECTS_FOR_GPA:
            classification_semester = self.student_manager.classify_gpa_4(gpa_4_semester)
        elif subjects_with_grades_count > 0:
            classification_semester = f"Chưa đủ {MIN_SUBJECTS_FOR_GPA} môn có điểm"
            
        ttk.Label(summary_semester_frame, text=f"Điểm trung bình học kỳ (Hệ 10): {gpa_10_semester if gpa_10_semester is not None else 'N/A'}", font=('Segoe UI', 10, 'bold'), style='White.TLabel').pack(anchor="w")
        ttk.Label(summary_semester_frame, text=f"Điểm trung bình học kỳ (Hệ 4): {gpa_4_semester if gpa_4_semester is not None else 'N/A'}", font=('Segoe UI', 10, 'bold'), style='White.TLabel').pack(anchor="w")
        ttk.Label(summary_semester_frame, text=f"Số tín chỉ đạt được trong học kỳ (>= 1.0): {total_credits_passed_semester}", font=('Segoe UI', 10, 'bold'), style='White.TLabel').pack(anchor="w")
        ttk.Label(summary_semester_frame, text=f"Phân loại điểm trung bình HK: {classification_semester}", font=('Segoe UI', 10, 'bold'), style='White.TLabel').pack(anchor="w")

        ttk.Separator(parent_frame, orient='horizontal').pack(fill='x', pady=5)


    def _calculate_cumulative_summary(self):
        """Tính toán và hiển thị tóm tắt toàn khóa."""
        
        # Gọi hàm tính GPA toàn khóa, truyền vào ngưỡng điểm ĐẠT (hệ 4)
        gpa_10, gpa_4, total_credits_learned, total_credits_passed = self.student_manager.calculate_student_gpa(self.ma_sv, self.diem_dat_mon_hoc_he4)
        
        classification = self.student_manager.classify_gpa_4(gpa_4)
        
        try:
            self.summary_labels["Điểm TB tích lũy (Hệ 10):"].config(text=f"{gpa_10:.2f}" if gpa_10 is not None else "N/A")
            self.summary_labels["Điểm TB tích lũy (Hệ 4):"].config(text=f"{gpa_4:.2f}" if gpa_4 is not None else "N/A")
            self.summary_labels["Tổng số tín chỉ đã học:"].config(text=str(total_credits_learned))
            self.summary_labels["Tổng số tín chỉ ĐẠT (>= 1.0):"].config(text=str(total_credits_passed)) # Hiển thị tín chỉ ĐẠT (>= 1.0)
            self.summary_labels["Xếp loại toàn khóa:"].config(text=classification)
            print("[Viewer] Đã cập nhật tóm tắt toàn khóa.")
        except tk.TclError as e:
             print(f"[Viewer] Lỗi khi cập nhật nhãn tóm tắt toàn khóa: {e}")

    # SỬA: Thêm hàm xuất Excel
    def _export_to_excel(self):
        """Xuất toàn bộ bảng điểm ra file Excel."""
        if not OPENPYXL_AVAILABLE:
            messagebox.showerror("Thiếu thư viện", "Vui lòng cài đặt 'openpyxl' để sử dụng chức năng này.", parent=self)
            return

        # 1. Kiểm tra dữ liệu
        if not self.grades_by_semester:
            messagebox.showwarning("Không có dữ liệu", "Không có dữ liệu điểm để xuất.", parent=self)
            return

        # 2. Lấy đường dẫn lưu file
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="Lưu Bảng điểm Excel",
            initialfile=f"BangDiem_{self.ma_sv}_{self.ho_ten}.xlsx"
        )
        if not file_path:
            return

        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "BangDiem"

            # 3. Định nghĩa Styles
            header_font = Font(bold=True, name='Arial', size=12)
            title_font = Font(bold=True, name='Arial', size=16, color="00008B")
            semester_title_font = Font(bold=True, name='Arial', size=14, color="003366")
            bold_font = Font(bold=True, name='Arial', size=11)
            center_align = Alignment(horizontal='center', vertical='center')
            left_align = Alignment(horizontal='left', vertical='center')
            thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                                 top=Side(style='thin'), bottom=Side(style='thin'))

            # 4. Ghi Tiêu đề và Thông tin Sinh viên
            ws.merge_cells('A1:I1')
            ws['A1'] = "BẢNG ĐIỂM SINH VIÊN"
            ws['A1'].font = title_font
            ws['A1'].alignment = center_align
            
            ws.append([]) # Dòng trống
            ws.append(["Mã sinh viên:", self.student_info.get('MaSV', 'N/A'), "", "Họ tên:", self.student_info.get('HoTen', 'N/A')])
            ws.cell(row=ws.max_row, column=2).font = bold_font
            ws.cell(row=ws.max_row, column=5).font = bold_font
            
            ws.append(["Lớp:", self.student_info.get('Lop', 'N/A'), "", "Khoa:", self.student_info.get('TenKhoa', 'N/A')])
            ws.append(["Ngày sinh:", self.student_info.get('NgaySinh', 'N/A'), "", "Giới tính:", self.student_info.get('GioiTinh', 'N/A')])
            ws.append([]) # Dòng trống
            
            current_row = ws.max_row

            # 5. Lặp qua các học kỳ và ghi dữ liệu
            col_headers = ["STT", "Mã Môn", "Tên Môn học", "Số TC", "Điểm QT", "Điểm Thi", "TK (10)", "TK (4)", "Điểm Chữ"]
            
            for semester, grades in self.grades_by_semester.items():
                # Tiêu đề học kỳ
                ws.merge_cells(f'A{current_row}:I{current_row}')
                ws[f'A{current_row}'] = f"HỌC KỲ {semester}"
                ws[f'A{current_row}'].font = semester_title_font
                ws[f'A{current_row}'].alignment = left_align
                current_row += 1
                
                # Tiêu đề cột
                ws.append(col_headers)
                header_row = ws.max_row
                for col in ws.iter_cols(min_row=header_row, max_row=header_row, min_col=1, max_col=len(col_headers)):
                    for cell in col:
                        cell.font = header_font
                        cell.alignment = center_align
                        cell.border = thin_border
                
                # Dữ liệu điểm (và tính toán tóm tắt kỳ)
                total_credits_semester_learned = 0
                weighted_sum_10_semester = 0.0
                weighted_sum_4_semester = 0.0
                subjects_with_grades_count = 0
                total_credits_passed_semester = 0
                
                for i, row in enumerate(grades):
                    diem_qt = row.get("DiemQuaTrinh")
                    diem_thi = row.get("DiemThi")
                    so_tc = row.get("SoTinChi")
                    so_tc_int = 0
                    if so_tc is not None:
                        try: so_tc_int = int(so_tc)
                        except (ValueError, TypeError): pass
                    
                    diem_tk10, diem_tk4, diem_chu = self.student_manager.calculate_final_grade(diem_qt, diem_thi)
                    
                    if diem_tk4 is not None:
                        total_credits_semester_learned += so_tc_int
                        subjects_with_grades_count += 1
                        if diem_tk10 is not None:
                            weighted_sum_10_semester += diem_tk10 * so_tc_int
                        weighted_sum_4_semester += diem_tk4 * so_tc_int
                        if diem_tk4 >= self.diem_dat_mon_hoc_he4:
                            total_credits_passed_semester += so_tc_int
                    
                    values = (
                        i + 1, row.get("MaMon", ""), row.get("TenMon", ""),
                        so_tc_int if so_tc_int > 0 else "",
                        diem_qt if diem_qt is not None else "",
                        diem_thi if diem_thi is not None else "",
                        diem_tk10 if diem_tk10 is not None else "",
                        diem_tk4 if diem_tk4 is not None else "",
                        diem_chu
                    )
                    ws.append(values)
                
                # Áp dụng border và căn lề
                for r in ws.iter_rows(min_row=header_row+1, max_row=ws.max_row, min_col=1, max_col=len(col_headers)):
                    for cell in r:
                        cell.border = thin_border
                        if cell.column_letter == 'C': cell.alignment = left_align
                        else: cell.alignment = center_align
                        
                # Tóm tắt học kỳ
                gpa_10_semester = round(weighted_sum_10_semester / total_credits_semester_learned, 2) if total_credits_semester_learned > 0 else None
                gpa_4_semester = round(weighted_sum_4_semester / total_credits_semester_learned, 2) if total_credits_semester_learned > 0 else None
                
                MIN_SUBJECTS_FOR_GPA = 5
                classification_semester = "Chưa xếp loại"
                if subjects_with_grades_count >= MIN_SUBJECTS_FOR_GPA:
                    classification_semester = self.student_manager.classify_gpa_4(gpa_4_semester)
                elif subjects_with_grades_count > 0:
                    classification_semester = f"Chưa đủ {MIN_SUBJECTS_FOR_GPA} môn"

                ws.append([]) # Dòng trống
                ws.append(["", "Điểm TB học kỳ (Hệ 10):", gpa_10_semester if gpa_10_semester is not None else 'N/A'])
                ws.cell(row=ws.max_row, column=2).font = bold_font
                ws.append(["", "Điểm TB học kỳ (Hệ 4):", gpa_4_semester if gpa_4_semester is not None else 'N/A'])
                ws.cell(row=ws.max_row, column=2).font = bold_font
                ws.append(["", "Tín chỉ đạt (>= 1.0):", total_credits_passed_semester])
                ws.cell(row=ws.max_row, column=2).font = bold_font
                ws.append(["", "Xếp loại học kỳ:", classification_semester])
                ws.cell(row=ws.max_row, column=2).font = bold_font
                ws.append([]) # Dòng trống
                current_row = ws.max_row + 1

            # 6. Ghi Tóm tắt Toàn khóa
            ws.merge_cells(f'A{current_row}:I{current_row}')
            ws[f'A{current_row}'] = "TỔNG KẾT TOÀN KHÓA"
            ws[f'A{current_row}'].font = semester_title_font
            ws.append([]) # Dòng trống
            
            ws.append(["Điểm TB tích lũy (Hệ 10):", self.summary_labels["Điểm TB tích lũy (Hệ 10):"].cget("text")])
            ws.cell(row=ws.max_row, column=1).font = bold_font
            ws.append(["Điểm TB tích lũy (Hệ 4):", self.summary_labels["Điểm TB tích lũy (Hệ 4):"].cget("text")])
            ws.cell(row=ws.max_row, column=1).font = bold_font
            ws.append(["Tổng số tín chỉ đã học:", self.summary_labels["Tổng số tín chỉ đã học:"].cget("text")])
            ws.cell(row=ws.max_row, column=1).font = bold_font
            ws.append(["Tổng số tín chỉ ĐẠT (>= 1.0):", self.summary_labels["Tổng số tín chỉ ĐẠT (>= 1.0):"].cget("text")])
            ws.cell(row=ws.max_row, column=1).font = bold_font
            ws.append(["Xếp loại toàn khóa:", self.summary_labels["Xếp loại toàn khóa:"].cget("text")])
            ws.cell(row=ws.max_row, column=1).font = bold_font

            # 7. Cài đặt độ rộng cột
            ws.column_dimensions['A'].width = 5  # STT
            ws.column_dimensions['B'].width = 12 # Mã Môn
            ws.column_dimensions['C'].width = 40 # Tên Môn
            ws.column_dimensions['D'].width = 8  # Số TC
            for col_letter in ['E', 'F', 'G', 'H', 'I']:
                ws.column_dimensions[col_letter].width = 10

            # 8. Lưu file
            wb.save(file_path)
            messagebox.showinfo("Thành công", f"Đã xuất file Excel thành công!\nĐã lưu tại: {file_path}", parent=self)

        except Exception as e:
            messagebox.showerror("Lỗi Xuất Excel", f"Đã xảy ra lỗi khi tạo file Excel:\n{e}", parent=self)
            print(f"[Viewer] Lỗi _export_to_excel: {e}")

    # SỬA LỖI: Ghi đè hàm _on_closing của BaseWindow (nếu có)
    # Hàm này được gọi bởi AppController khi đóng
    def _on_closing(self):
        """Xử lý khi đóng cửa sổ (hủy bind cuộn chuột)."""
        print(f"Cửa sổ Viewer của {self.ma_sv} đang đóng...")
        try:
            # Hủy bind_all để tránh ảnh hưởng cửa sổ khác
            self.master.unbind_all("<MouseWheel>") 
        except tk.TclError:
            pass # Lỗi nếu master đã bị hủy
        
        # Frame không có hàm destroy() của Toplevel
        # AppController sẽ gọi destroy() trên Toplevel
        pass