import tkinter as tk
from tkinter import ttk, font

def configure_styles(root):
    """
    Cấu hình và định nghĩa tất cả style cho ứng dụng Tkinter.
    Phiên bản này sử dụng màu sắc hiện đại hơn.
    """
    style = ttk.Style(root)

    # --- Bảng màu (Palette) ---
    COLOR_PRIMARY = "#1976D2"         # Xanh dương đậm (cho nút chính, highlight)
    COLOR_PRIMARY_ACTIVE = "#42A5F5"  # Xanh dương nhạt (khi hover)
    COLOR_DARK_BLUE = "#2C3E50"      # Xanh than (cho Sidebar)
    COLOR_LIGHT_TEXT = "#ECF0F1"     # Chữ trắng ngà (trên nền Sidebar)
    COLOR_BACKGROUND = "#F5F5F5"     # Nền nội dung (xám rất nhạt)
    COLOR_WHITE = "#FFFFFF"         # Nền trắng
    COLOR_BLACK = "#212121"         # Màu chữ chính
    COLOR_RED = "#E74C3C"            # Màu đỏ (cho nút Đăng xuất)
    COLOR_RED_ACTIVE = "#C0392B"     # Đỏ đậm (khi hover)
    COLOR_GREY_LIGHT = "#EEEEEE"     # Viền, nền tiêu đề Treeview
    COLOR_LINK_BLUE = "#0078D7"      # Màu xanh cho link
    
    # --- Định nghĩa Font ---
    try:
        DEFAULT_FONT_FAMILY = "Segoe UI"
        DEFAULT_FONT_SIZE = 10
        DEFAULT_FONT = font.Font(family=DEFAULT_FONT_FAMILY, size=DEFAULT_FONT_SIZE)
        DEFAULT_FONT_BOLD = font.Font(family=DEFAULT_FONT_FAMILY, size=DEFAULT_FONT_SIZE, weight="bold")
        
        font.nametofont("TkDefaultFont").configure(family=DEFAULT_FONT_FAMILY, size=DEFAULT_FONT_SIZE)
        font.nametofont("TkTextFont").configure(family=DEFAULT_FONT_FAMILY, size=DEFAULT_FONT_SIZE)
        font.nametofont("TkFixedFont").configure(family="Consolas", size=DEFAULT_FONT_SIZE)
        
        # Gán font vào root để các frame con có thể truy cập nếu cần
        root.font_default = DEFAULT_FONT
        root.font_bold = DEFAULT_FONT_BOLD
        root.heading_font = font.Font(family=DEFAULT_FONT_FAMILY, size=18, weight="bold")

    except tk.TclError:
        print("Font 'Segoe UI' không khả dụng, sử dụng font mặc định.")
        root.font_bold = font.Font(weight="bold") # Fallback

    # --- Style cho các Frame ---
    style.configure('TFrame', background=COLOR_BACKGROUND) # Nền mặc định
    style.configure('White.TFrame', background=COLOR_WHITE)
    style.configure('Content.TFrame', background=COLOR_BACKGROUND)

    # --- Style cho Label ---
    style.configure('TLabel', background=COLOR_BACKGROUND, foreground=COLOR_BLACK, font=DEFAULT_FONT)
    style.configure('White.TLabel', background=COLOR_WHITE, foreground=COLOR_BLACK, font=DEFAULT_FONT)
    
    # Style cho tiêu đề Đăng nhập
    style.configure("BlueTitle.TLabel", 
                    background=COLOR_WHITE, 
                    foreground=COLOR_PRIMARY, 
                    font=('Segoe UI', 18, 'bold'))
    
    # MỚI: Style cho Link (Quên mật khẩu, Đổi mật khẩu)
    link_font = font.Font(family=DEFAULT_FONT_FAMILY, size=9, underline=True)
    style.configure('Link.TLabel', 
                    background=COLOR_WHITE, 
                    foreground=COLOR_LINK_BLUE, 
                    font=link_font)
    style.map('Link.TLabel', foreground=[('active', COLOR_PRIMARY_ACTIVE)]) # Thêm hiệu ứng hover

    # --- Style cho LabelFrame ---
    style.configure('TLabelframe', background=COLOR_BACKGROUND, relief="solid", borderwidth=1, bordercolor=COLOR_GREY_LIGHT)
    style.configure('TLabelframe.Label', background=COLOR_BACKGROUND, foreground=COLOR_BLACK, font=DEFAULT_FONT_BOLD)
    style.configure('White.TLabelframe', background=COLOR_WHITE, relief="flat", borderwidth=1, bordercolor=COLOR_GREY_LIGHT)
    style.configure('White.TLabelframe.Label', background=COLOR_WHITE, foreground=COLOR_BLACK, font=('Segoe UI', 11, 'bold'))

    # --- Style cho Nút (Button) ---
    style.configure('TButton', font=DEFAULT_FONT_BOLD, padding=6)
    
    # Nút chính (Accent)
    style.configure('Accent.TButton',
                    font=DEFAULT_FONT_BOLD,
                    foreground=COLOR_WHITE,
                    background=COLOR_PRIMARY,
                    padding=(8, 6),
                    relief="flat",
                    borderwidth=0)
    style.map('Accent.TButton',
              background=[('active', COLOR_PRIMARY_ACTIVE)])
              
    # Nút Đăng nhập (Login Window)
    style.configure("Login.TButton", 
                    font=('Segoe UI', 11, 'bold'), 
                    foreground='white', 
                    background=COLOR_PRIMARY,
                    padding=(10, 8))
    style.map("Login.TButton",
              background=[('active', COLOR_PRIMARY_ACTIVE)],
              foreground=[('active', 'white')])

    # --- Style cho Treeview (Bảng) ---
    style.configure("Treeview",
                    background=COLOR_WHITE,
                    foreground=COLOR_BLACK,
                    rowheight=25,
                    fieldbackground=COLOR_WHITE,
                    relief="solid",
                    borderwidth=1)
    style.map('Treeview',
              background=[('selected', COLOR_PRIMARY)],
              foreground=[('selected', COLOR_WHITE)])

    style.configure("Treeview.Heading",
                    font=DEFAULT_FONT_BOLD,
                    background=COLOR_GREY_LIGHT,
                    foreground=COLOR_BLACK,
                    relief="flat",
                    padding=(5, 5))
    style.map("Treeview.Heading",
              background=[('active', COLOR_GREY_LIGHT)])

    # --- Style cho AppShell (Header và Sidebar) ---
    style.configure('Header.TFrame', background=COLOR_WHITE, relief='solid', borderwidth=0, bordercolor=COLOR_GREY_LIGHT, padding=(0,0,0,1))
    style.configure('Header.TLabel', background=COLOR_WHITE, foreground=COLOR_DARK_BLUE, font=('Segoe UI', 14, 'bold'))
    
    style.configure('Sidebar.TFrame', background=COLOR_DARK_BLUE)
    style.configure('SidebarTitle.TLabel', background=COLOR_DARK_BLUE, 
                    foreground=COLOR_LIGHT_TEXT, font=('Segoe UI', 12, 'bold'), 
                    anchor='center', padding=5)
                    
    # (Các style cho tk.Button trên Sidebar không cần định nghĩa ở đây)
    
    # --- Style cho Combobox ---
    style.configure('TCombobox', padding=5, fieldbackground=COLOR_WHITE)
    style.map('TCombobox',
              fieldbackground=[('readonly', COLOR_WHITE)],
              selectbackground=[('readonly', COLOR_WHITE)],
              selectforeground=[('readonly', COLOR_BLACK)])
              
    # --- Style cho Radiobutton ---
    style.configure('White.TRadiobutton', background=COLOR_WHITE)