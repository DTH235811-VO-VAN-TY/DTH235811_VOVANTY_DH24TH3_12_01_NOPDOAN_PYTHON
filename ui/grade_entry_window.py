import tkinter as tk
from tkinter import ttk, messagebox, filedialog
# SỬA: Bỏ BaseWindow
# from ui.base_window import BaseWindow 
from core.student_manager import StudentManager # Import manager để xử lý điểm
# Thêm import để hỗ trợ Xuất Excel
try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("Cảnh báo: Thư viện 'openpyxl' chưa được cài đặt. Chức năng Xuất Excel sẽ bị vô hiệu hóa.")
    print("Chạy lệnh: pip install openpyxl")

# SỬA: Kế thừa từ ttk.Frame
class EnterGradesDetailWindow(ttk.Frame):
    """
    Frame chi tiết để (Giáo viên) nhập, sửa, xóa điểm cho một sinh viên.
    (Đã chuyển đổi từ Toplevel sang Frame)
    """
    def __init__(self, master, db_connector, controller, **kwargs):
        # SỬA: Gọi super() của Frame
        super().__init__(master, **kwargs)
        
        # SỬA: Khởi tạo các biến này là None, chúng sẽ được
        # điền bởi hàm load_student_data()
        self.ma_sv = None
        self.ho_ten = None
        self.lop = None
        self.ma_khoa = None 
        
        self.db_connector = db_connector
        self.controller = controller # Lưu controller
        self.role = self.controller.current_user_role # Lấy vai trò từ controller
        self.student_manager = StudentManager(self.db_connector)
        self.subjects_data = {} # Lưu trữ {ma_mon: (ten_mon, so_tc, hoc_ky)}
        self.current_semester = tk.IntVar(value=1) # Biến lưu học kỳ đang chọn

        # SỬA: Bỏ super() của BaseWindow
        # super().__init__(master, db_connector, f"Điểm SV: {ho_ten} ({ma_sv}) - Lớp: {lop}", "1100x750")
        
        # SỬA: Thêm style nền trắng
        self.config(style='White.TFrame')

        print(f"[GradeWindow] Frame được khởi tạo. Vai trò người xem: {self.role}")

        # SỬA: Các hàm này sẽ được gọi bởi load_student_data()
        # self._load_all_subjects_for_major() 
        self._create_widgets()
        # self._load_subjects_for_selected_semester() 
        
        # SỬA: Áp dụng quyền dựa trên vai trò của người dùng
        # (Nếu không phải GV/Admin, thì vô hiệu hóa)
        if self.role != "Teacher" and self.role != "Admin":
            self._apply_student_permissions()


    def load_student_data(self, ma_sv, ho_ten, lop, ma_khoa):
        """
        Hàm được gọi từ bên ngoài (Controller) để tải thông tin SV mới.
        Đây là "entry point" mới cho frame này.
        """
        print(f"[GradeWindow] Đang tải dữ liệu cho SV: {ma_sv}, Khoa: {ma_khoa}")
        
        # 1. Cập nhật thông tin SV
        self.ma_sv = ma_sv
        self.ho_ten = ho_ten
        self.lop = lop
        self.ma_khoa = ma_khoa

        # 2. Cập nhật các nhãn thông tin trên UI
        try:
            self.info_ma_sv_label.config(text=f"Mã SV: {self.ma_sv}")
            self.info_ho_ten_label.config(text=f"Họ tên: {self.ho_ten}")
            self.info_lop_label.config(text=f"Lớp: {self.lop}")
        except tk.TclError as e:
            print(f"[GradeWindow] Lỗi cập nhật nhãn (có thể do frame đang đóng): {e}")
        except AttributeError:
             print("[GradeWindow] Lỗi: Các nhãn thông tin chưa được tạo.")

        # 3. Tải dữ liệu môn học (dựa trên khoa mới)
        self._load_all_subjects_for_major()
        
        # 4. Cập nhật combobox học kỳ (dựa trên môn học mới)
        self._update_semester_combobox()

        # 5. Tải điểm cho học kỳ mặc định
        self._load_subjects_for_selected_semester()
        
        # 6. Xóa các form nhập liệu
        self._clear_grade_entries()

    def _create_widgets(self):
        # SỬA: main_frame là 'self'. Thêm padx=10
        
        # --- SỬA THỨ TỰ PACK: ---
        
        # 1. ĐẨY KHUNG TÓM TẮT XUỐNG DƯỚI CÙNG TRƯỚC TIÊN
        summary_frame = ttk.LabelFrame(self, text="Tổng kết Học kỳ", padding="10", style='White.TLabelframe') 
        summary_frame.pack(side="bottom", fill="x", pady=(10, 5), padx=10) # SỬA: side="bottom"
        
        # (Thêm widget vào summary_frame)
        self.summary_labels = {}
        summary_fields = [ "Điểm TB học kỳ (Hệ 10):", "Điểm TB học kỳ (Hệ 4):",
                           "Tổng số tín chỉ học kỳ:", "Số môn đã có điểm:", "Xếp loại học kỳ:"]
        for i, field in enumerate(summary_fields):
            lbl_name = ttk.Label(summary_frame, text=field, font=('Segoe UI', 10, 'bold'), style='White.TLabel')
            lbl_name.grid(row=i, column=0, sticky="w", padx=5, pady=2)
            lbl_value = ttk.Label(summary_frame, text="", font=('Segoe UI', 10), style='White.TLabel')
            lbl_value.grid(row=i, column=1, sticky="w", padx=5, pady=2)
            self.summary_labels[field] = lbl_value
        summary_frame.columnconfigure(1, weight=1)

        # 2. PACK KHUNG THÔNG TIN VÀ NHẬP LIỆU (ở trên cùng)
        top_frame = ttk.Frame(self, style='White.TFrame')
        top_frame.pack(side="top", fill="x", pady=5, padx=10) # SỬA: side="top"

        info_frame = ttk.LabelFrame(top_frame, text="Thông tin Sinh viên", style='White.TLabelframe')
        info_frame.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=5)
        
        self.info_ma_sv_label = ttk.Label(info_frame, text="Mã SV: (Đang chờ...)", font=('Segoe UI', 10, 'bold'), style='White.TLabel')
        self.info_ma_sv_label.pack(anchor="w", padx=5, pady=2)
        self.info_ho_ten_label = ttk.Label(info_frame, text="Họ tên: (Đang chờ...)", font=('Segoe UI', 10, 'bold'), style='White.TLabel')
        self.info_ho_ten_label.pack(anchor="w", padx=5, pady=2)
        self.info_lop_label = ttk.Label(info_frame, text="Lớp: (Đang chờ...)", font=('Segoe UI', 10, 'bold'), style='White.TLabel')
        self.info_lop_label.pack(anchor="w", padx=5, pady=2)

        entry_frame = ttk.LabelFrame(top_frame, text="Nhập thông tin điểm", style='White.TLabelframe')
        entry_frame.pack(side="left", fill="x", expand=True, ipady=5)

        # ... (Toàn bộ widget trong entry_frame giữ nguyên) ...
        ttk.Label(entry_frame, text="Chọn Học Kỳ:", style='White.TLabel').grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.semester_combo = ttk.Combobox(entry_frame, textvariable=self.current_semester,
                                           values=[], state="readonly", width=5)
        self.semester_combo.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.semester_combo.bind("<<ComboboxSelected>>", self._load_subjects_for_selected_semester)
        ttk.Label(entry_frame, text="Mã môn:", style='White.TLabel').grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.subject_combo = ttk.Combobox(entry_frame, state="readonly", width=28)
        self.subject_combo.grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        self.subject_combo.bind("<<ComboboxSelected>>", self._on_subject_selected)
        ttk.Label(entry_frame, text="Tên môn:", style='White.TLabel').grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.ten_mon_entry = ttk.Entry(entry_frame, width=30, state="readonly")
        self.ten_mon_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(entry_frame, text="Số tín chỉ:", style='White.TLabel').grid(row=3, column=0, sticky="w", padx=5, pady=2)
        self.so_tc_entry = ttk.Entry(entry_frame, width=30, state="readonly")
        self.so_tc_entry.grid(row=3, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(entry_frame, text="Điểm quá trình:", style='White.TLabel').grid(row=4, column=0, sticky="w", padx=5, pady=2)
        self.diem_qt_entry = ttk.Entry(entry_frame, width=30)
        self.diem_qt_entry.grid(row=4, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(entry_frame, text="Điểm thi:", style='White.TLabel').grid(row=5, column=0, sticky="w", padx=5, pady=2)
        self.diem_thi_entry = ttk.Entry(entry_frame, width=30)
        self.diem_thi_entry.grid(row=5, column=1, sticky="ew", padx=5, pady=2)
        self.grade_entries = { "Tên môn": self.ten_mon_entry, "Số tín chỉ": self.so_tc_entry,
                               "Điểm quá trình": self.diem_qt_entry, "Điểm thi": self.diem_thi_entry }
        entry_frame.columnconfigure(1, weight=1)

        # 3. PACK KHUNG NÚT BẤM (ở trên)
        button_frame = ttk.Frame(self, style='White.TFrame') 
        button_frame.pack(side="top", fill="x", pady=10, padx=10) # SỬA: side="top"
        
        # ... (Toàn bộ các nút trong button_frame giữ nguyên) ...
        self.btn_add = ttk.Button(button_frame, text="Thêm điểm", command=self._add_grade)
        self.btn_add.pack(side="left", padx=5)
        self.btn_update = ttk.Button(button_frame, text="Sửa điểm", command=self._update_grade)
        self.btn_update.pack(side="left", padx=5)
        self.btn_delete = ttk.Button(button_frame, text="Xóa điểm", command=self._delete_grade)
        self.btn_delete.pack(side="left", padx=5)
        self.btn_clear = ttk.Button(button_frame, text="Làm mới Form", command=self._clear_grade_entries)
        self.btn_clear.pack(side="left", padx=5)
        excel_state = "normal" if OPENPYXL_AVAILABLE else "disabled"
        self.btn_excel = ttk.Button(button_frame, text="Xuất Excel", command=self._export_to_excel, state=excel_state)
        self.btn_excel.pack(side="left", padx=20)
        if not OPENPYXL_AVAILABLE:
            ttk.Label(button_frame, text="(Cần 'pip install openpyxl')", foreground="red", style='White.TLabel').pack(side="left")
        self.btn_back = ttk.Button(button_frame, text="Quay lại DS Sinh viên", command=self._go_back)
        self.btn_back.pack(side="right", padx=5)

        # 4. PACK KHUNG TREEVIEW (ở giữa, fill=both, expand=True)
        tree_frame = ttk.LabelFrame(self, text="Danh sách điểm đã nhập (theo học kỳ)", style='White.TLabelframe') 
        tree_frame.pack(side="top", fill="both", expand=True, pady=(5,10), padx=10) # SỬA: side="top", expand=True
        
        # ... (Toàn bộ widget trong tree_frame giữ nguyên) ...
        columns = ("MaMon", "TenMon", "SoTC", "DiemQT", "DiemThi", "DiemTK10", "DiemTK4", "DiemChu")
        self.grades_tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        headings = ["Mã môn", "Tên môn", "Số TC", "Điểm QT", "Điểm Thi", "TK (10)", "TK (4)", "Điểm Chữ"]
        widths = [80, 220, 60, 80, 80, 80, 80, 80]
        for col, head, w in zip(columns, headings, widths):
            self.grades_tree.heading(col, text=head, anchor=tk.CENTER)
            self.grades_tree.column(col, width=w, anchor=tk.CENTER)
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.grades_tree.yview)
        vsb.pack(side="right", fill="y")
        self.grades_tree.configure(yscrollcommand=vsb.set)
        self.grades_tree.pack(fill="both", expand=True)
        self.grades_tree.bind("<<TreeviewSelect>>", self._on_grade_tree_select)
        
        # 5. KHUNG TÓM TẮT ĐÃ ĐƯỢC PACK Ở BƯỚC 1

    # SỬA: Hàm mới để quay lại trang QLSV
    def _go_back(self):
        """Quay lại frame Quản lý Sinh viên."""
        print("[GradeWindow] Yêu cầu quay lại 'ManageStudents'.")
        # Giờ đây controller cần có hàm show_frame
        self.controller.show_frame("ManageStudents")

    def _apply_student_permissions(self):
        """Vô hiệu hóa các chức năng chỉnh sửa cho Sinh viên."""
        # (Hàm này giữ nguyên, nhưng giờ nó áp dụng cho Frame)
        print("[GradeWindow] Áp dụng quyền 'Không phải GV/Admin'.")
        self.diem_qt_entry.config(state="readonly")
        self.diem_thi_entry.config(state="readonly")
        self.subject_combo.config(state="disabled")
        self.btn_add.config(state="disabled")
        self.btn_update.config(state="disabled")
        self.btn_delete.config(state="disabled")
        self.btn_clear.config(state="disabled")
        self.btn_excel.config(state="normal" if OPENPYXL_AVAILABLE else "disabled")
        # Nút Quay lại luôn bật
        self.btn_back.config(state="normal")
        self.semester_combo.config(state="readonly")

    def _load_all_subjects_for_major(self):
        """Tải TẤT CẢ môn học của Khoa vào self.subjects_data."""
        if not self.ma_khoa:
            print("[GradeWindow] Lỗi: Không có ma_khoa để tải môn học.")
            self.subjects_data = {}
            return
            
        print(f"[GradeWindow] Đang tải TẤT CẢ môn học cho khoa: {self.ma_khoa}")
        subjects = self.student_manager.get_subjects_by_major_and_semester(self.ma_khoa, semester=None)
        if subjects is None:
            messagebox.showerror("Lỗi", "Không thể tải danh sách môn học.", parent=self)
            self.subjects_data = {}
            return
        if isinstance(subjects, list):
            self.subjects_data = {s.get('MaMon'): (s.get('TenMon'), s.get('SoTinChi'), s.get('HocKy'))
                                  for s in subjects if s.get('MaMon')}
            print(f"[GradeWindow] Đã tải {len(self.subjects_data)} môn học tổng cộng cho khoa {self.ma_khoa}.")
        else:
            messagebox.showerror("Lỗi dữ liệu", "Định dạng danh sách môn học không đúng.", parent=self)
            self.subjects_data = {}

    # SỬA: Hàm mới để cập nhật combobox kỳ
    def _update_semester_combobox(self):
        """Cập nhật danh sách học kỳ trong combobox."""
        semesters_in_major = sorted(list(set(s[2] for s in self.subjects_data.values() if s[2] is not None)))
        print(f"[GradeWindow] Các kỳ học có môn: {semesters_in_major}")
        self.semester_combo.config(values=semesters_in_major if semesters_in_major else [1])
        if semesters_in_major: self.current_semester.set(semesters_in_major[0])
        else: self.current_semester.set(1)

    def _load_subjects_for_selected_semester(self, event=None):
        """Tải danh sách môn học cho kỳ được chọn VÀ tải điểm."""
        selected_semester = self.current_semester.get()
        print(f"[GradeWindow] Đã chọn kỳ {selected_semester}. Đang tải lại môn học...")
        
        subjects_in_selected_semester = {
            ma_mon: details for ma_mon, details in self.subjects_data.items()
            if details[2] == selected_semester 
        }

        subject_codes_list = sorted(list(subjects_in_selected_semester.keys()))
        print(f"[GradeWindow] Các môn trong kỳ {selected_semester}: {subject_codes_list}")
        
        self.subject_combo['values'] = subject_codes_list
        self.subject_combo.set('') 
        self._clear_subject_details() 

        # Tải lại điểm cho kỳ này
        self._load_grades(semester=selected_semester)
        self._clear_grade_entries() # Xóa form nhập điểm

    def _on_subject_selected(self, event=None):
        """Tự động điền Tên môn và Số TC khi chọn Mã môn."""
        selected_ma_mon = self.subject_combo.get()
        if selected_ma_mon in self.subjects_data:
            ten_mon, so_tc, _ = self.subjects_data[selected_ma_mon] 
            self._update_subject_details(ten_mon, so_tc)
        else:
             self._clear_subject_details()

    def _update_subject_details(self, ten_mon, so_tc):
        """Cập nhật Tên môn và Số TC trên form."""
        self.ten_mon_entry.config(state="normal")
        self.so_tc_entry.config(state="normal")
        self.ten_mon_entry.delete(0, tk.END)
        self.ten_mon_entry.insert(0, ten_mon if ten_mon is not None else "")
        self.so_tc_entry.delete(0, tk.END)
        self.so_tc_entry.insert(0, so_tc if so_tc is not None else "")
        self.ten_mon_entry.config(state="readonly")
        self.so_tc_entry.config(state="readonly")

    def _clear_subject_details(self):
         """Xóa Tên môn và Số tín chỉ."""
         self._update_subject_details(None, None)

    def _calculate_final_grade(self, qt_str, thi_str):
        """Tính điểm tổng kết từ điểm quá trình và điểm thi."""
        try:
            qt = float(qt_str) if qt_str not in [None, ''] else None
            thi = float(thi_str) if thi_str not in [None, ''] else None
            if qt is None or thi is None: return None, None, ""
            diem_tk10 = round(qt * 0.3 + thi * 0.7, 1)
            if diem_tk10 >= 8.5: diem_tk4, diem_chu = 4.0, "A"
            elif diem_tk10 >= 7.0: diem_tk4, diem_chu = 3.0, "B"
            elif diem_tk10 >= 5.5: diem_tk4, diem_chu = 2.0, "C"
            elif diem_tk10 >= 4.0: diem_tk4, diem_chu = 1.0, "D"
            else: diem_tk4, diem_chu = 0.0, "F"
            return diem_tk10, diem_tk4, diem_chu
        except (ValueError, TypeError): return None, None, ""

    def _classify_gpa_4(self, gpa_4):
        """Phân loại học lực dựa trên GPA hệ 4."""
        if gpa_4 is None: return "Chưa xếp loại"
        if gpa_4 >= 3.6: return "Xuất sắc"
        if gpa_4 >= 3.2: return "Giỏi"
        if gpa_4 >= 2.5: return "Khá"
        if gpa_4 >= 2.0: return "Trung bình"
        if gpa_4 >= 1.0: return "Yếu"
        return "Kém"

    def _load_grades(self, semester=None):
        """Tải, hiển thị điểm của học kỳ được chọn và tính tóm tắt cho kỳ đó."""
        print(f"[GradeWindow] Đang tải điểm cho sinh viên {self.ma_sv}, kỳ {semester}")
        for item in self.grades_tree.get_children():
            self.grades_tree.delete(item)
            
        # SỬA: Kiểm tra self.ma_sv
        if not self.ma_sv:
            print("[GradeWindow] Bỏ qua tải điểm vì chưa chọn SV.")
            return

        grades_data = self.student_manager.get_student_grades(self.ma_sv, semester=semester)
        print(f"[GradeWindow] Dữ liệu điểm nhận được từ manager: {grades_data}")

        total_credits_semester = 0
        weighted_sum_10_semester = 0.0
        weighted_sum_4_semester = 0.0
        subjects_with_grades_count = 0

        if grades_data:
            for row in grades_data:
                diem_qt = row.get("DiemQuaTrinh")
                diem_thi = row.get("DiemThi")
                so_tc = row.get("SoTinChi")
                ma_mon = row.get("MaMon")
                print(f"[GradeWindow] Processing row: MaMon={ma_mon}, SoTC={so_tc}, DiemQT={diem_qt}, DiemThi={diem_thi}")
                if so_tc is None:
                    print(f"[GradeWindow] Cảnh báo: Bỏ qua môn {ma_mon} vì không có số tín chỉ.")
                    continue
                try: so_tc_int = int(so_tc)
                except (ValueError, TypeError):
                     print(f"[GradeWindow] Cảnh báo: Số tín chỉ không hợp lệ '{so_tc}' cho môn {ma_mon}")
                     continue

                # SỬA LỖI: Gọi hàm tính điểm từ self
                diem_tk10, diem_tk4, diem_chu = self._calculate_final_grade(diem_qt, diem_thi)

                if diem_tk4 is not None:
                    total_credits_semester += so_tc_int
                    if diem_tk10 is not None:
                         weighted_sum_10_semester += diem_tk10 * so_tc_int
                    weighted_sum_4_semester += diem_tk4 * so_tc_int
                    subjects_with_grades_count += 1
                    print(f"[GradeWindow] Môn {ma_mon} hợp lệ: TC={so_tc_int}, TK10={diem_tk10}, TK4={diem_tk4}")

                values = ( ma_mon, row.get("TenMon", ""), so_tc_int,
                           diem_qt if diem_qt is not None else "", diem_thi if diem_thi is not None else "",
                           diem_tk10 if diem_tk10 is not None else "", diem_tk4 if diem_tk4 is not None else "", diem_chu)
                self.grades_tree.insert("", "end", values=values)
                print(f"[GradeWindow] Đã thêm vào Treeview: {values}")
        else:
             print("[GradeWindow] Không tìm thấy dữ liệu điểm nào cho kỳ này.")

        # --- Tính toán và hiển thị tóm tắt HỌC KỲ ---
        gpa_10_semester = None; gpa_4_semester = None
        classification_semester = "Chưa xếp loại"
        
        # SỬA LOGIC: Đặt ngưỡng cứng là 5 môn
        MIN_SUBJECTS_FOR_GPA = 5
        
        print(f"[GradeWindow] Tính toán tóm tắt: total_credits={total_credits_semester}, count={subjects_with_grades_count}, required_count={MIN_SUBJECTS_FOR_GPA}")
        
        if total_credits_semester > 0:
            gpa_10_semester = round(weighted_sum_10_semester / total_credits_semester, 2)
            gpa_4_semester = round(weighted_sum_4_semester / total_credits_semester, 2)
            # Chỉ xếp loại nếu đủ 5 môn CÓ ĐIỂM
            if subjects_with_grades_count >= MIN_SUBJECTS_FOR_GPA:
                classification_semester = self._classify_gpa_4(gpa_4_semester)
            else:
                classification_semester = f"Chưa đủ {MIN_SUBJECTS_FOR_GPA} môn"
            print(f"[GradeWindow] GPA10={gpa_10_semester}, GPA4={gpa_4_semester}, Xếp loại={classification_semester}")
        else:
             print("[GradeWindow] Chưa có điểm/tín chỉ nào trong kỳ.")

        try:
            self.summary_labels["Điểm TB học kỳ (Hệ 10):"].config(text=f"{gpa_10_semester:.2f}" if gpa_10_semester is not None else "N/A")
            self.summary_labels["Điểm TB học kỳ (Hệ 4):"].config(text=f"{gpa_4_semester:.2f}" if gpa_4_semester is not None else "N/A")
            self.summary_labels["Tổng số tín chỉ học kỳ:"].config(text=str(total_credits_semester))
            self.summary_labels["Số môn đã có điểm:"].config(text=str(subjects_with_grades_count))
            self.summary_labels["Xếp loại học kỳ:"].config(text=classification_semester)
            print("[GradeWindow] Đã cập nhật nhãn tóm tắt.")
        except tk.TclError as e:
             print(f"[GradeWindow] Lỗi khi cập nhật nhãn tóm tắt: {e}")

    def _on_grade_tree_select(self, event):
        """Hiển thị thông tin điểm được chọn lên form."""
        selected_item = self.grades_tree.focus()
        if not selected_item: return
        values = self.grades_tree.item(selected_item, "values")
        print(f"[GradeWindow] Đã chọn hàng: {values}")
        if len(values) < 5: return
        ma_mon_selected = values[0]
        current_semester_subjects = self.subject_combo['values']
        if ma_mon_selected in current_semester_subjects:
             self.subject_combo.set(ma_mon_selected)
             self._on_subject_selected()
             self.diem_qt_entry.delete(0, tk.END)
             self.diem_qt_entry.insert(0, values[3]) # Điểm QT
             self.diem_thi_entry.delete(0, tk.END)
             self.diem_thi_entry.insert(0, values[4]) # Điểm Thi
             print(f"[GradeWindow] Đã điền form cho môn {ma_mon_selected}")
        else:
             messagebox.showinfo("Thông tin", f"Môn '{ma_mon_selected}' thuộc học kỳ khác.", parent=self)
             self._clear_grade_entries()

    def _clear_grade_entries(self):
        """Xóa trắng các trường nhập liệu điểm."""
        print("[GradeWindow] Đang xóa form nhập liệu.")
        self.subject_combo.set('')
        self._clear_subject_details()
        self.diem_qt_entry.delete(0, tk.END)
        self.diem_thi_entry.delete(0, tk.END)
        if self.grades_tree.focus():
            self.grades_tree.selection_remove(self.grades_tree.focus())

    def _validate_and_get_grade_data(self, for_update=False):
        """Kiểm tra và lấy dữ liệu từ form nhập điểm."""
        ma_mon = self.subject_combo.get()
        diem_qt_str = self.diem_qt_entry.get().strip()
        diem_thi_str = self.diem_thi_entry.get().strip()
        print(f"[GradeWindow] Validate data: MaMon={ma_mon}, QT={diem_qt_str}, Thi={diem_thi_str}")
        if not ma_mon:
             messagebox.showerror("Thiếu thông tin", "Vui lòng chọn Mã môn.", parent=self)
             return None
        if not all([diem_qt_str, diem_thi_str]):
            messagebox.showerror("Thiếu thông tin", "Vui lòng nhập đầy đủ Điểm quá trình và Điểm thi.", parent=self)
            return None
        try:
            diem_qt = float(diem_qt_str)
            diem_thi = float(diem_thi_str)
            if not (0 <= diem_qt <= 10 and 0 <= diem_thi <= 10):
                raise ValueError("Điểm phải nằm trong khoảng từ 0 đến 10.")
            print("[GradeWindow] Dữ liệu hợp lệ.")
            return {"Mã môn": ma_mon, "Điểm quá trình": diem_qt, "Điểm thi": diem_thi}
        except ValueError as e:
            messagebox.showerror("Lỗi định dạng", f"Dữ liệu điểm không hợp lệ: {e}", parent=self)
            print(f"[GradeWindow] Lỗi validate: {e}")
            return None

    def _add_grade(self):
        """Xử lý thêm điểm mới cho sinh viên."""
        print("[GradeWindow] Gọi hàm _add_grade")
        data = self._validate_and_get_grade_data()
        if data is None: return

        # --- Kiểm tra môn tiên quyết ---
        can_add, reason = self.student_manager.check_prerequisites(self.ma_sv, data["Mã môn"])
        if not can_add:
            messagebox.showerror("Lỗi môn tiên quyết", f"Không thể thêm điểm.\nLý do: {reason}", parent=self)
            print(f"[GradeWindow] Thêm điểm bị chặn do thiếu môn tiên quyết: {reason}")
            return
        
        print(f"[GradeWindow] Đã qua kiểm tra môn tiên quyết. Dữ liệu gửi đi để thêm: {data}")
        success, message = self.student_manager.add_grade(self.ma_sv, data)
        print(f"[GradeWindow] Kết quả add_grade: success={success}, message='{message}'")
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self._load_grades(semester=self.current_semester.get())
            self._clear_grade_entries()
        else: messagebox.showerror("Lỗi", message, parent=self)

    def _update_grade(self):
        """Xử lý cập nhật điểm đã có."""
        print("[GradeWindow] Gọi hàm _update_grade")
        selected_item = self.grades_tree.focus()
        if not selected_item:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn môn học trong bảng điểm để sửa.", parent=self); return
        try: ma_mon_to_update = self.grades_tree.item(selected_item, "values")[0]
        except IndexError: messagebox.showerror("Lỗi", "Không thể xác định Mã môn từ hàng đã chọn.", parent=self); return

        print(f"[GradeWindow] Môn cần sửa: {ma_mon_to_update}")
        current_semester_subjects = self.subject_combo['values']
        if ma_mon_to_update not in current_semester_subjects:
             messagebox.showerror("Lỗi", "Bạn chỉ có thể sửa điểm của môn học thuộc học kỳ đang được chọn.", parent=self)
             return

        data = self._validate_and_get_grade_data(for_update=True)
        if data is None: return
        data["Mã môn"] = ma_mon_to_update
        print(f"[GradeWindow] Dữ liệu gửi đi để sửa: {data}")

        success, message = self.student_manager.update_grade(self.ma_sv, data)
        print(f"[GradeWindow] Kết quả update_grade: success={success}, message='{message}'")
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self._load_grades(semester=self.current_semester.get())
            self._clear_grade_entries()
        else: messagebox.showerror("Lỗi", message, parent=self)

    def _delete_grade(self):
        """Xử lý xóa điểm của một môn học."""
        print("[GradeWindow] Gọi hàm _delete_grade")
        selected_item = self.grades_tree.focus()
        if not selected_item:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn môn học trong bảng điểm để xóa.", parent=self); return
        try: ma_mon = self.grades_tree.item(selected_item, "values")[0]
        except IndexError: messagebox.showerror("Lỗi", "Không thể xác định Mã môn từ hàng đã chọn.", parent=self); return

        print(f"[GradeWindow] Môn cần xóa: {ma_mon}")
        current_semester_subjects = self.subject_combo['values']
        if ma_mon not in current_semester_subjects:
             messagebox.showerror("Lỗi", "Bạn chỉ có thể xóa điểm của môn học thuộc học kỳ đang được chọn.", parent=self)
             return

        if messagebox.askyesno("Xác nhận", f"Bạn chắc chắn muốn xóa điểm môn {ma_mon}?", parent=self):
            print(f"[GradeWindow] Dữ liệu gửi đi để xóa: MaSV={self.ma_sv}, MaMon={ma_mon}")
            success, message = self.student_manager.delete_grade(self.ma_sv, ma_mon)
            print(f"[GradeWindow] Kết quả delete_grade: success={success}, message='{message}'")
            if success:
                messagebox.showinfo("Thành công", message, parent=self)
                self._load_grades(semester=self.current_semester.get())
                self._clear_grade_entries()
            else: messagebox.showerror("Lỗi", message, parent=self)

    def _export_to_excel(self):
        """Xuất dữ liệu Treeview và Tóm tắt ra file Excel."""
        if not OPENPYXL_AVAILABLE:
            messagebox.showerror("Thiếu thư viện", "Vui lòng cài đặt 'openpyxl' để sử dụng chức năng này.", parent=self)
            return

        data_rows = []
        for item_id in self.grades_tree.get_children():
            data_rows.append(self.grades_tree.item(item_id)['values'])
        if not data_rows:
            messagebox.showwarning("Không có dữ liệu", "Không có điểm nào trong học kỳ này để xuất.", parent=self)
            return

        summary_data = {
            "GPA 10": self.summary_labels["Điểm TB học kỳ (Hệ 10):"].cget("text"),
            "GPA 4": self.summary_labels["Điểm TB học kỳ (Hệ 4):"].cget("text"),
            "Tín chỉ": self.summary_labels["Tổng số tín chỉ học kỳ:"].cget("text"),
            "Số môn": self.summary_labels["Số môn đã có điểm:"].cget("text"),
            "Xếp loại": self.summary_labels["Xếp loại học kỳ:"].cget("text")
        }

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="Lưu file điểm Excel",
            initialfile=f"BangDiem_{self.ma_sv}_HK{self.current_semester.get()}.xlsx"
        )
        if not file_path: return

        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = f"Điểm HK {self.current_semester.get()}"

            header_font = Font(bold=True, name='Arial', size=11)
            title_font = Font(bold=True, name='Arial', size=14, color="00008B")
            bold_font = Font(bold=True, name='Arial', size=10)
            center_align = Alignment(horizontal='center', vertical='center')
            left_align = Alignment(horizontal='left', vertical='center')
            thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                                 top=Side(style='thin'), bottom=Side(style='thin'))
            
            ws.merge_cells('A1:H1')
            ws['A1'] = f"BẢNG ĐIỂM HỌC KỲ {self.current_semester.get()}"
            ws['A1'].font = title_font
            ws['A1'].alignment = center_align

            ws.append([])
            ws.append(["Mã SV:", self.ma_sv, "", "Họ tên:", self.ho_ten])
            ws.append(["Lớp:", self.lop, "", "Khoa:", self.ma_khoa])
            ws.append([])

            col_headers = ["Mã môn", "Tên môn", "Số TC", "Điểm QT", "Điểm Thi", "TK (10)", "TK (4)", "Điểm Chữ"]
            ws.append(col_headers)
            header_start_row = ws.max_row
            for col in ws.iter_cols(min_row=header_start_row, max_row=header_start_row, min_col=1, max_col=len(col_headers)):
                for cell in col:
                    cell.font = header_font
                    cell.alignment = center_align
                    cell.border = thin_border

            for row in data_rows:
                ws.append(row)

            for row in ws.iter_rows(min_row=header_start_row+1, max_row=ws.max_row, min_col=1, max_col=len(col_headers)):
                for cell in row:
                    cell.border = thin_border
                    if cell.column_letter == 'B': cell.alignment = left_align
                    else: cell.alignment = center_align

            ws.column_dimensions['A'].width = 12
            ws.column_dimensions['B'].width = 35
            ws.column_dimensions['C'].width = 8
            for col_letter in ['D', 'E', 'F', 'G', 'H']:
                 ws.column_dimensions[col_letter].width = 10

            summary_start_row = ws.max_row + 2
            ws[f'A{summary_start_row}'] = "TỔNG KẾT HỌC KỲ"
            ws[f'A{summary_start_row}'].font = header_font
            
            ws[f'A{summary_start_row+1}'] = "Điểm TB học kỳ (Hệ 10):"; ws[f'A{summary_start_row+1}'].font = bold_font
            ws[f'B{summary_start_row+1}'] = summary_data["GPA 10"]
            
            ws[f'A{summary_start_row+2}'] = "Điểm TB học kỳ (Hệ 4):"; ws[f'A{summary_start_row+2}'].font = bold_font
            ws[f'B{summary_start_row+2}'] = summary_data["GPA 4"]

            ws[f'D{summary_start_row+1}'] = "Tổng số tín chỉ học kỳ:"; ws[f'D{summary_start_row+1}'].font = bold_font
            ws[f'E{summary_start_row+1}'] = summary_data["Tín chỉ"]
            
            ws[f'D{summary_start_row+2}'] = "Số môn đã có điểm:"; ws[f'D{summary_start_row+2}'].font = bold_font
            ws[f'E{summary_start_row+2}'] = summary_data["Số môn"]

            ws[f'A{summary_start_row+4}'] = "Xếp loại học kỳ:"; ws[f'A{summary_start_row+4}'].font = bold_font
            ws[f'B{summary_start_row+4}'] = summary_data["Xếp loại"]; ws[f'B{summary_start_row+4}'].font = bold_font
            
            wb.save(file_path)
            messagebox.showinfo("Thành công", f"Đã xuất file Excel thành công!\nĐã lưu tại: {file_path}", parent=self)

        except Exception as e:
            messagebox.showerror("Lỗi Xuất Excel", f"Đã xảy ra lỗi khi tạo file Excel:\n{e}", parent=self)
            print(f"[GradeWindow] Lỗi _export_to_excel: {e}")