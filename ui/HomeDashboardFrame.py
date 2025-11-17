import tkinter as tk
from tkinter import ttk, font
from core.student_manager import StudentManager # Cần StudentManager

# Sửa: Kế thừa trực tiếp từ ttk.Frame
class HomeDashboardFrame(ttk.Frame):
    """
    Frame Trang chủ (Home)
    - Admin/GV: Hiển thị các thẻ thống kê tổng quan và top SV.
    - SV: Hiển thị thông tin cá nhân và GPA tổng kết.
    Sửa lỗi: Thêm 'role' và 'ma_sv' vào __init__.
    Sửa lỗi: Lấy đúng 'self.ten_khoa' thay vì 'self.controller.ten_khoa'.
    """
    def __init__(self, master, db_connector, controller, ma_khoa, role, ma_sv, **kwargs):
        super().__init__(master, **kwargs)
        self.master = master
        self.db_connector = db_connector
        self.controller = controller
        self.ma_khoa = ma_khoa # Khoa của GV (None nếu Admin) hoặc SV
        self.role = role # Vai trò Admin/Teacher/Student
        self.ma_sv = ma_sv # MaSV (None nếu Admin/GV)
        self.student_manager = StudentManager(self.db_connector)
        
        self.config(style='White.TFrame')
        
        # SỬA LỖI: Lấy TenKhoa (nếu là GV hoặc SV) và lưu vào self.ten_khoa
        self.ten_khoa = ""
        if self.ma_khoa: # Áp dụng cho cả GV và SV
            khoa_info = self.student_manager.get_khoa_info(self.ma_khoa)
            if khoa_info:
                self.ten_khoa = khoa_info.get('TenKhoa', self.ma_khoa)
        
        self._create_widgets()
        self._load_statistics() # Tải dữ liệu tương ứng với vai trò

    def _create_widgets(self):
        """Tạo các widget cho trang chủ."""
        
        if self.role == 'Admin' or self.role == 'Teacher':
            self._create_admin_teacher_widgets()
        else: # Student
            self._create_student_widgets()
        
    def _create_admin_teacher_widgets(self):
        """Tạo giao diện Trang chủ cho Admin/Giáo viên."""
        
        # Tiêu đề chính
        ttk.Label(self, text="Trang chủ Tổng quan", font=('Segoe UI', 18, 'bold'), style='White.TLabel').pack(anchor="w", padx=10, pady=10)
        
        # --- Khung chứa các thẻ Thống kê ---
        stats_frame = ttk.Frame(self, style='White.TFrame')
        stats_frame.pack(fill="x", pady=10)
        
        self.stat_sv_frame = self._create_stat_card(stats_frame, "Tổng số Sinh viên", "👤")
        self.stat_sv_frame.pack(side="left", fill="x", expand=True, padx=10)
        
        self.stat_mh_frame = self._create_stat_card(stats_frame, "Tổng số Môn học", "📚")
        self.stat_mh_frame.pack(side="left", fill="x", expand=True, padx=10)

        self.stat_khoa_frame = self._create_stat_card(stats_frame, "Tổng số Khoa", "🏫")
        self.stat_khoa_frame.pack(side="left", fill="x", expand=True, padx=10)
        
        if self.role != "Admin":
            self.stat_khoa_frame.pack_forget()

        # --- Khung Bảng SV Xuất Sắc ---
        top_student_frame_text = "Sinh viên có GPA cao nhất"
        if self.role == "Admin":
            top_student_frame_text += " các Khoa"
        else:
            top_student_frame_text += f" Khoa {self.ten_khoa}" # Dùng self.ten_khoa
            
        top_student_frame = ttk.LabelFrame(self, text=top_student_frame_text, 
                                           style='White.TLabelframe', padding="10")
        top_student_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        cols = ("MaSV", "HoTen", "TenKhoa", "GPA_10", "GPA_4", "XepLoai")
        self.top_student_tree = ttk.Treeview(top_student_frame, columns=cols, show="headings", height=10)
        self.top_student_tree.pack(fill="both", expand=True, side="left")
        
        headings = {"MaSV": "Mã SV", "HoTen": "Họ Tên", "TenKhoa": "Khoa", 
                    "GPA_10": "GPA (10)", "GPA_4": "GPA (4)", "XepLoai": "Xếp loại"}
        widths = {"MaSV": 100, "HoTen": 180, "TenKhoa": 150, "GPA_10": 80, "GPA_4": 80, "XepLoai": 100}

        for col, head in headings.items():
            self.top_student_tree.heading(col, text=head, anchor=tk.CENTER)
            self.top_student_tree.column(col, width=widths[col], anchor="w" if col in ["HoTen", "TenKhoa"] else "center")
            
        if self.role == "Teacher":
            self.top_student_tree.column("TenKhoa", width=0, stretch=tk.NO)
            
        vsb = ttk.Scrollbar(top_student_frame, orient="vertical", command=self.top_student_tree.yview)
        vsb.pack(side="right", fill="y")
        self.top_student_tree.configure(yscrollcommand=vsb.set)
        self.top_student_tree.bind("<<TreeviewSelect>>", lambda e: "break")
        
    def _create_student_widgets(self):
        """Tạo giao diện Trang chủ cho Sinh viên."""
        
        ttk.Label(self, text=f"Chào mừng, {self.controller.current_username}!", 
                  font=('Segoe UI', 18, 'bold'), style='White.TLabel').pack(anchor="w", padx=10, pady=10)

        # --- Khung Thông tin Sinh viên ---
        info_frame = ttk.LabelFrame(self, text="Thông tin cá nhân", padding="15", style='White.TLabelframe')
        info_frame.pack(fill="x", expand=False, pady=10, padx=10)
        
        self.info_labels = {}
        info_fields = ["Họ và tên:", "Lớp:", "Khoa:", "Ngày sinh:", "Giới tính:"]
        for i, field in enumerate(info_fields):
            ttk.Label(info_frame, text=field, font=('Segoe UI', 11), style='White.TLabel').grid(row=i, column=0, sticky="w", padx=5, pady=5)
            lbl_value = ttk.Label(info_frame, text="Đang tải...", font=('Segoe UI', 11, 'bold'), style='White.TLabel')
            lbl_value.grid(row=i, column=1, sticky="w", padx=5, pady=5)
            self.info_labels[field] = lbl_value
        
        # --- Khung Tóm tắt GPA Toàn khóa ---
        summary_frame = ttk.LabelFrame(self, text="Kết quả học tập Tích lũy", padding="15", style='White.TLabelframe')
        summary_frame.pack(fill="x", expand=False, pady=10, padx=10)

        self.summary_labels_gpa = {}
        summary_fields_gpa = [
            "Điểm TB tích lũy (Hệ 10):",
            "Điểm TB tích lũy (Hệ 4):",
            "Tổng số tín chỉ đã học:",
            "Tổng số tín chỉ ĐẠT (>= 1.0):",
            "Xếp loại toàn khóa:"
        ]
        for i, field in enumerate(summary_fields_gpa):
            lbl_name = ttk.Label(summary_frame, text=field, font=('Segoe UI', 10, 'bold'), style='White.TLabel')
            lbl_name.grid(row=i, column=0, sticky="w", padx=5, pady=5)
            lbl_value = ttk.Label(summary_frame, text="N/A", font=('Segoe UI', 10), style='White.TLabel')
            lbl_value.grid(row=i, column=1, sticky="w", padx=5, pady=5)
            self.summary_labels_gpa[field] = lbl_value
            
        summary_frame.columnconfigure(1, weight=1)

    
    def _create_stat_card(self, parent, title, icon_text):
        """Hàm trợ giúp tạo một thẻ thống kê (cho GV/Admin)."""
        card = ttk.LabelFrame(parent, text=title, style='White.TLabelframe', width=200, height=100)
        card.pack_propagate(False)
        
        icon_label = ttk.Label(card, text=icon_text, font=('Segoe UI Symbol', 28), 
                               style='White.TLabel', anchor="center")
        icon_label.pack(side="left", padx=15)
        
        value_label = ttk.Label(card, text="...", font=('Segoe UI', 24, 'bold'), 
                                style='White.TLabel', anchor="e")
        value_label.pack(side="right", padx=20)
        
        card.value_label = value_label
        return card

    def _load_statistics(self):
        """Tải dữ liệu thống kê (cho GV/Admin) hoặc Thông tin (cho SV)."""
        
        if self.role == 'Admin' or self.role == 'Teacher':
            print("[HomeFrame] Đang tải thống kê (GV/Admin)...")
            stats = {}
            top_students = []
            
            # Lấy thống kê chung (luôn cần cho Thẻ và Top SV)
            temp_stats = self.student_manager.get_overall_statistics(diem_dat_he4=1.0)
            if not temp_stats:
                 print("[HomeFrame] Không thể tải dữ liệu thống kê.")
                 return

            if self.role == "Admin":
                stats = temp_stats
                top_students = stats.get('top_students_by_khoa', [])
            else: # Teacher
                stats_khoa = self.student_manager.get_khoa_statistics(self.ma_khoa, diem_dat_he4=1.0)
                stats['total_students'] = sum(stats_khoa.values()) if stats_khoa else 0
                stats['total_subjects'] = len(self.student_manager.get_subjects_by_major_and_semester(self.ma_khoa))
                
                # SỬA LỖI: So sánh với self.ten_khoa (đã được lấy trong __init__)
                top_students = [sv for sv in temp_stats.get('top_students_by_khoa', []) if sv.get('TenKhoa') == self.ten_khoa]
            
            # 1. Cập nhật các thẻ
            self.stat_sv_frame.value_label.config(text=str(stats.get('total_students', 0)))
            self.stat_mh_frame.value_label.config(text=str(stats.get('total_subjects', 0)))
            if self.role == "Admin":
                self.stat_khoa_frame.value_label.config(text=str(stats.get('total_khoas', 0)))

            # 2. Cập nhật bảng Top Sinh viên
            for item in self.top_student_tree.get_children():
                self.top_student_tree.delete(item)
            
            if top_students:
                for sv in top_students:
                    values = (
                        sv.get('MaSV'), sv.get('HoTen'), sv.get('TenKhoa'),
                        f"{sv.get('GPA_10'):.2f}" if sv.get('GPA_10') is not None else "N/A",
                        f"{sv.get('GPA_4'):.2f}" if sv.get('GPA_4') is not None else "N/A",
                        sv.get('XepLoai', 'N/A')
                    )
                    self.top_student_tree.insert("", "end", values=values)
                    
        else: # Student
            print("[HomeFrame] Đang tải thông tin (Sinh viên)...")
            # 1. Tải thông tin chi tiết
            student_info = self.student_manager.get_student_details(self.ma_sv)
            if student_info:
                self.info_labels["Họ và tên:"].config(text=student_info.get('HoTen', 'N/A'))
                self.info_labels["Lớp:"].config(text=student_info.get('Lop', 'N/A'))
                self.info_labels["Khoa:"].config(text=student_info.get('TenKhoa', 'N/A'))
                self.info_labels["Ngày sinh:"].config(text=student_info.get('NgaySinh', 'N/A'))
                self.info_labels["Giới tính:"].config(text=student_info.get('GioiTinh', 'N/A'))
            
            # 2. Tải thông tin GPA
            gpa_10, gpa_4, total_credits_learned, total_credits_passed = self.student_manager.calculate_student_gpa(self.ma_sv, diem_dat_he4=1.0)
            classification = self.student_manager.classify_gpa_4(gpa_4)
            
            self.summary_labels_gpa["Điểm TB tích lũy (Hệ 10):"].config(text=f"{gpa_10:.2f}" if gpa_10 is not None else "N/A")
            self.summary_labels_gpa["Điểm TB tích lũy (Hệ 4):"].config(text=f"{gpa_4:.2f}" if gpa_4 is not None else "N/A")
            self.summary_labels_gpa["Tổng số tín chỉ đã học:"].config(text=str(total_credits_learned))
            self.summary_labels_gpa["Tổng số tín chỉ ĐẠT (>= 1.0):"].config(text=str(total_credits_passed))
            self.summary_labels_gpa["Xếp loại toàn khóa:"].config(text=classification)