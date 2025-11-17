import tkinter as tk
from tkinter import ttk, messagebox
# SỬA: Bỏ BaseWindow, chỉ kế thừa Frame
# from ui.base_window import BaseWindow
from core.student_manager import StudentManager # Dùng chung manager

# SỬA: Kế thừa từ ttk.Frame
class AccountManagementWindow(ttk.Frame):
    """
    Frame cho Admin quản lý (Thêm, Sửa, Xóa) tài khoản.
    (Đã được chuyển đổi từ Toplevel sang Frame).
    """
    def __init__(self, master, db_connector, controller, **kwargs):
        # SỬA: Gọi super() của ttk.Frame
        super().__init__(master, **kwargs) 
        
        self.controller = controller
        self.student_manager = StudentManager(db_connector) # Dùng manager để lấy danh sách Khoa
        
        # SỬA: Bỏ super() của BaseWindow và các cài đặt Toplevel
        # super().__init__(master, db_connector, "Quản lý Tài khoản", "800x500")
        # self.master.resizable(False, False)
        
        # Thêm style nền trắng
        self.config(style='White.TFrame') 
        
        self.khoa_data = {} # {TenKhoa: MaKhoa}
        
        self._load_khoa_data()
        self._create_widgets()
        self._load_data() # SỬA: Đổi tên hàm

    def _load_khoa_data(self):
        """Tải danh sách khoa cho Combobox."""
        khoa_list = self.student_manager.get_all_khoas()
        if khoa_list:
            self.khoa_data = {k.get("TenKhoa"): k.get("MaKhoa") for k in khoa_list}

    def _create_widgets(self):
        # SỬA: main_frame bây giờ là 'self'
        # main_frame = ttk.Frame(self.master, padding="10")
        # main_frame.pack(fill="both", expand=True)

        # --- Khung Nhập liệu ---
        # SỬA: Thêm 'self' làm cha và style
        input_frame = ttk.LabelFrame(self, text="Thông tin Tài khoản", padding="10", style='White.TLabelframe')
        input_frame.pack(fill="x", pady=10, padx=10) # Thêm padx

        ttk.Label(input_frame, text="Tên đăng nhập (Username):", style='White.TLabel').grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.username_entry = ttk.Entry(input_frame, width=30)
        self.username_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        ttk.Label(input_frame, text="Mật khẩu:", style='White.TLabel').grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.password_entry = ttk.Entry(input_frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        ttk.Label(input_frame, text="Vai trò (Role):", style='White.TLabel').grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.role_var = tk.StringVar()
        self.role_combo = ttk.Combobox(input_frame, textvariable=self.role_var, 
                                       values=["Admin", "Teacher", "Student"], 
                                       state="readonly", width=28)
        self.role_combo.grid(row=0, column=3, sticky="ew", padx=5, pady=5)
        self.role_combo.bind("<<ComboboxSelected>>", self._on_role_selected)

        ttk.Label(input_frame, text="Khoa (Nếu là GV):", style='White.TLabel').grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.khoa_var = tk.StringVar()
        self.khoa_combo = ttk.Combobox(input_frame, textvariable=self.khoa_var, 
                                       values=sorted(list(self.khoa_data.keys())), 
                                       state="disabled", width=28) # Mặc định vô hiệu hóa
        self.khoa_combo.grid(row=1, column=3, sticky="ew", padx=5, pady=5)
        
        input_frame.columnconfigure(1, weight=1)
        input_frame.columnconfigure(3, weight=1)

        # --- Nút chức năng ---
        # SỬA: Thêm 'self' làm cha và style
        button_frame = ttk.Frame(self, style='White.TFrame')
        button_frame.pack(fill="x", pady=5, padx=10) # Thêm padx
        
        ttk.Button(button_frame, text="Thêm Tài khoản", command=self._add_account).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Sửa Tài khoản", command=self._update_account).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Xóa Tài khoản", command=self._delete_account).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Làm mới Form", command=self._clear_entries).pack(side="left", padx=5)


        # --- Treeview hiển thị Tài khoản ---
        # SỬA: Thêm 'self' làm cha và style
        tree_frame = ttk.LabelFrame(self, text="Danh sách Tài khoản", padding="10", style='White.TLabelframe')
        tree_frame.pack(fill="both", expand=True, pady=(10, 10), padx=10) # Thêm padx/pady

        columns = ("Username", "Role", "MaKhoa")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        self.tree.heading("Username", text="Tên đăng nhập")
        self.tree.column("Username", width=200, anchor="w")
        self.tree.heading("Role", text="Vai trò")
        self.tree.column("Role", width=100, anchor="center")
        self.tree.heading("MaKhoa", text="Mã Khoa (GV)")
        self.tree.column("MaKhoa", width=100, anchor="center")
        
        self.tree.pack(fill="both", expand=True, side="left")
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        vsb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    def _on_role_selected(self, event=None):
        """Bật/tắt Combobox Khoa dựa trên Vai trò."""
        if self.role_var.get() == "Teacher":
            self.khoa_combo.config(state="readonly")
        else:
            self.khoa_combo.config(state="disabled")
            self.khoa_var.set("") # Xóa chọn khoa nếu không phải GV

    # SỬA: Đổi tên thành _load_data để AppShell gọi
    def _load_data(self, clear_search=False):
        """Tải danh sách tài khoản lên Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        accounts = self.student_manager.get_all_accounts() # Cần thêm hàm này vào Manager
        if accounts:
            for acc in accounts:
                values = (
                    acc.get("Username", ""),
                    acc.get("Role", ""),
                    acc.get("MaKhoa", "") # Hiển thị MaKhoa
                )
                self.tree.insert("", "end", values=values)
        
        # SỬA: Chỉ clear khi được yêu cầu (hoặc khi tải lần đầu)
        if clear_search:
            self._clear_entries()

    def _on_tree_select(self, event):
        """Điền thông tin tài khoản đã chọn lên form."""
        selected_item = self.tree.focus()
        if not selected_item: return
        values = self.tree.item(selected_item, "values")
        if not values: return

        self.username_entry.config(state="normal")
        self.username_entry.delete(0, tk.END); self.username_entry.insert(0, values[0])
        self.username_entry.config(state="readonly") # Khóa Username khi sửa

        self.password_entry.delete(0, tk.END)
        # SỬA: Placeholder chỉ hoạt động trên ttk.Entry (hoặc custom)
        # Cách đơn giản là chèn và xóa
        self.password_entry.insert(0, "(Giữ trống nếu không đổi)")
        # Sửa: Thêm bind để xóa placeholder khi focus
        self.password_entry.bind("<FocusIn>", self._on_pass_focus_in)
        self.password_entry.bind("<FocusOut>", self._on_pass_focus_out)


        self.role_var.set(values[1])
        self._on_role_selected() # Kích hoạt combobox khoa nếu là Teacher
        
        ma_khoa = values[2]
        if ma_khoa:
            # Tìm TenKhoa từ MaKhoa
            try:
                ten_khoa = next(ten for ten, ma in self.khoa_data.items() if ma == ma_khoa)
                self.khoa_var.set(ten_khoa)
            except StopIteration:
                self.khoa_var.set("")
        else:
            self.khoa_var.set("")
            
    # --- Hàm hỗ trợ placeholder cho Mật khẩu ---
    def _on_pass_focus_in(self, event):
        if self.password_entry.get() == "(Giữ trống nếu không đổi)":
            self.password_entry.delete(0, tk.END)

    def _on_pass_focus_out(self, event):
        if not self.password_entry.get():
            self.password_entry.insert(0, "(Giữ trống nếu không đổi)")
    # --- Hết hàm hỗ trợ ---

    def _clear_entries(self):
        """Xóa trắng form."""
        self.username_entry.config(state="normal")
        self.username_entry.delete(0, tk.END)
        
        # Sửa: Gỡ bind và xóa
        self.password_entry.unbind("<FocusIn>")
        self.password_entry.unbind("<FocusOut>")
        self.password_entry.delete(0, tk.END)

        self.role_var.set("")
        self.khoa_var.set("")
        self.khoa_combo.config(state="disabled")
        if self.tree.focus():
            self.tree.selection_remove(self.tree.focus())

    def _get_data_from_form(self, is_update=False):
        """Lấy dữ liệu từ form."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_var.get()
        ten_khoa = self.khoa_var.get()
        ma_khoa = self.khoa_data.get(ten_khoa) if role == "Teacher" else None

        if not username or not role:
            # SỬA: parent=self
            messagebox.showerror("Thiếu thông tin", "Tên đăng nhập và Vai trò là bắt buộc.", parent=self)
            return None
        
        if role == "Teacher" and not ma_khoa:
             # SỬA: parent=self
             messagebox.showerror("Thiếu thông tin", "Giáo viên phải được gán một Khoa.", parent=self)
             return None
             
        if not is_update and not password:
             # SỬA: parent=self
             messagebox.showerror("Thiếu thông tin", "Mật khẩu là bắt buộc khi thêm mới.", parent=self)
             return None
             
        # SỬA: Xử lý placeholder
        if is_update and password == "(Giữ trống nếu không đổi)":
            password = "" # Gửi chuỗi rỗng nếu không đổi

        return {
            "Username": username,
            "Password": password, # Sẽ là "" nếu Sửa mà không đổi
            "Role": role,
            "MaKhoa": ma_khoa
        }

    def _add_account(self):
        """Thêm tài khoản mới."""
        data = self._get_data_from_form(is_update=False)
        if data is None: return
        
        # Kiểm tra thêm: Nếu là SV, Username phải khớp MaSV
        if data["Role"] == "Student":
            if not self.student_manager.get_student_details(data["Username"]):
                 # SỬA: parent=self
                 messagebox.showerror("Lỗi", f"Không tìm thấy Sinh viên với Mã SV: {data['Username']}.\nKhông thể tạo tài khoản.", parent=self)
                 return

        success, message = self.student_manager.add_account(data)
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self._load_data()
        else:
            messagebox.showerror("Lỗi", message, parent=self) # SỬA: parent=self

    def _update_account(self):
        """Cập nhật tài khoản đã chọn."""
        if not self.tree.focus():
             # SỬA: parent=self
             messagebox.showwarning("Chưa chọn", "Vui lòng chọn một tài khoản để sửa.", parent=self)
             return
             
        data = self._get_data_from_form(is_update=True)
        if data is None: return

        success, message = self.student_manager.update_account(data)
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self._load_data()
        else:
            messagebox.showerror("Lỗi", message, parent=self) # SỬA: parent=self

    def _delete_account(self):
        """Xóa tài khoản đã chọn."""
        selected_item = self.tree.focus()
        if not selected_item:
             # SỬA: parent=self
             messagebox.showwarning("Chưa chọn", "Vui lòng chọn một tài khoản để xóa.", parent=self)
             return
        
        try:
             username = self.tree.item(selected_item, "values")[0]
             role = self.tree.item(selected_item, "values")[1]
        except IndexError:
             # SỬA: parent=self
             messagebox.showerror("Lỗi", "Không thể lấy Tên đăng nhập từ hàng đã chọn.", parent=self)
             return
             
        if role == "Admin":
             # SỬA: parent=self
             messagebox.showerror("Không thể xóa", "Không thể xóa tài khoản Admin từ giao diện này.", parent=self)
             return
             
        # SỬA: parent=self
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa tài khoản '{username}'?", parent=self, icon='warning'):
            success, message = self.student_manager.delete_account(username)
            if success:
                messagebox.showinfo("Thành công", message, parent=self)
                self._load_data()
            else:
                messagebox.showerror("Lỗi", message, parent=self) # SỬA: parent=self