import tkinter as tk
from tkinter import ttk, messagebox
from gui_invoice import InvoiceWindow   # import giao diện hóa đơn

class AdminApp(tk.Tk):
    def __init__(self, store, auth):
        super().__init__()
        self.title("YONEX - Quản lý sản phẩm")
        self.geometry("1200x700")
        self.configure(bg="#f8fafc")
        self.store = store
        self.auth = auth

        # Modern color scheme
        self.PRIMARY_COLOR = "#1e40af"
        self.SECONDARY_COLOR = "#0f172a"
        self.ACCENT_COLOR = "#f59e0b"
        self.BG_COLOR = "#f8fafc"
        self.CARD_BG = "#ffffff"
        self.TEXT_PRIMARY = "#1e293b"
        self.TEXT_SECONDARY = "#64748b"
        self.BORDER_COLOR = "#e2e8f0"

        # Style hiện đại
        style = ttk.Style(self)
        style.theme_use('default')

        # Treeview style
        style.configure("Treeview",
                        background="#ffffff",
                        foreground=self.TEXT_PRIMARY,
                        fieldbackground="#ffffff",
                        rowheight=32,
                        borderwidth=1,
                        relief="solid",
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background=self.PRIMARY_COLOR,
                        foreground="white",
                        font=("Segoe UI", 10, "bold"),
                        borderwidth=0)
        style.map("Treeview", background=[('selected', '#1e40af')], foreground=[('selected', 'white')])
        style.map("Treeview.Heading", background=[('active', '#1e3a8a')])

        # Button styles
        style.configure("Primary.TButton",
                        font=("Segoe UI", 10, "bold"),
                        relief="flat",
                        borderwidth=0)
        style.map("Primary.TButton",
                  background=[('active', '#1e3a8a')])

        style.configure("Success.TButton",
                        font=("Segoe UI", 10, "bold"),
                        relief="flat",
                        borderwidth=0)
        style.map("Success.TButton",
                  background=[('active', '#059669')])

        # Entry style
        style.configure("Custom.TEntry",
                        fieldbackground="#ffffff",
                        foreground=self.TEXT_PRIMARY,
                        font=("Segoe UI", 10),
                        borderwidth=1,
                        relief="solid")

        self._build()
        self._load()

    def _build(self):
        # Header
        header = tk.Frame(self, bg=self.PRIMARY_COLOR, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = tk.Frame(header, bg=self.PRIMARY_COLOR)
        header_content.pack(fill="both", expand=True, padx=20, pady=(8, 10))
        
        info_frame = tk.Frame(header_content, bg=self.PRIMARY_COLOR)
        info_frame.pack(anchor="w", pady=(0, 5))
        tk.Label(info_frame, text=f"Người dùng: {self.auth.current.get('HO_TEN', 'Unknown')}", 
                font=("Segoe UI", 9), fg="#e0e7ff", bg=self.PRIMARY_COLOR).pack(side="left", padx=(0, 20))
        tk.Label(info_frame, text=f"Vai trò: {self.auth.role()}", 
                font=("Segoe UI", 9), fg="#e0e7ff", bg=self.PRIMARY_COLOR).pack(side="left")
        
        tk.Label(header_content, text="📋 QUẢN LÝ SẢN PHẨM YONEX", 
                font=("Segoe UI", 18, "bold"), fg="white", bg=self.PRIMARY_COLOR).pack(anchor="w")

        # Main content
        main_frame = tk.Frame(self, bg=self.BG_COLOR)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Left panel - Products list
        left_panel = tk.Frame(main_frame, bg=self.CARD_BG, relief="solid", bd=1)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(left_panel, text="📦 Danh sách sản phẩm", font=("Segoe UI", 12, "bold"), 
                fg=self.PRIMARY_COLOR, bg=self.CARD_BG).pack(fill="x", padx=15, pady=10, ipady=5)

        # Bảng sản phẩm
        tree_frame = tk.Frame(left_panel, bg=self.CARD_BG)
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        self.tree = ttk.Treeview(tree_frame, columns=("MA_VOT","TEN_VOT","GIA_BAN"),
                                 show="headings", height=18, style="Treeview")
        self.tree.heading("MA_VOT", text="Mã vợt")
        self.tree.heading("TEN_VOT", text="Tên sản phẩm")
        self.tree.heading("GIA_BAN", text="Giá (VNĐ)")
        self.tree.column("MA_VOT", width=90, anchor="center")
        self.tree.column("TEN_VOT", width=380, anchor="w")
        self.tree.column("GIA_BAN", width=120, anchor="e")
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # Right panel - Form
        right_panel = tk.Frame(main_frame, bg=self.CARD_BG, relief="solid", bd=1, width=300)
        right_panel.pack(side="right", fill="both", padx=(10, 0))
        right_panel.pack_propagate(False)

        tk.Label(right_panel, text="✏️ Thông tin sản phẩm", font=("Segoe UI", 12, "bold"),
                fg=self.PRIMARY_COLOR, bg=self.CARD_BG).pack(fill="x", padx=15, pady=10, ipady=5)

        form_frame = tk.Frame(right_panel, bg=self.CARD_BG)
        form_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        # Form fields
        tk.Label(form_frame, text="Mã vợt:", font=("Segoe UI", 9, "bold"), 
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(5, 2))
        self.ent_ma = ttk.Entry(form_frame, width=30, style="Custom.TEntry")
        self.ent_ma.pack(fill="x", pady=(0, 12), ipady=8)
        
        tk.Label(form_frame, text="Tên vợt:", font=("Segoe UI", 9, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(5, 2))
        self.ent_ten = ttk.Entry(form_frame, width=30, style="Custom.TEntry")
        self.ent_ten.pack(fill="x", pady=(0, 12), ipady=8)
        
        tk.Label(form_frame, text="Giá bán (VNĐ):", font=("Segoe UI", 9, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(5, 2))
        self.ent_gia = ttk.Entry(form_frame, width=30, style="Custom.TEntry")
        self.ent_gia.pack(fill="x", pady=(0, 20), ipady=8)

        # Buttons - each on one line with hover effect
        if self.auth.can("create"):
            btn_add = tk.Button(form_frame, text="➕ THÊM", width=28, font=("Segoe UI", 9, "bold"),
                              bg="#10b981", fg="white", bd=0, relief="flat", cursor="hand2",
                              activebackground="#059669", activeforeground="white",
                              command=self._add, padx=0, pady=8)
            btn_add.pack(fill="x", pady=(0, 5), ipady=6)
        
        if self.auth.can("update"):
            btn_edit = tk.Button(form_frame, text="✏️ SỬA", width=28, font=("Segoe UI", 9, "bold"),
                              bg="#3b82f6", fg="white", bd=0, relief="flat", cursor="hand2",
                              activebackground="#1d4ed8", activeforeground="white",
                              command=self._update, padx=0, pady=8)
            btn_edit.pack(fill="x", pady=(0, 5), ipady=6)
        
        if self.auth.can("delete"):
            btn_del = tk.Button(form_frame, text="🗑️ XÓA", width=28, font=("Segoe UI", 9, "bold"),
                              bg="#ef4444", fg="white", bd=0, relief="flat", cursor="hand2",
                              activebackground="#dc2626", activeforeground="white",
                              command=self._delete, padx=0, pady=8)
            btn_del.pack(fill="x", ipady=6)

        # Bottom bar
        bottom_bar = tk.Frame(self, bg=self.SECONDARY_COLOR, height=60)
        bottom_bar.pack(fill="x")
        bottom_bar.pack_propagate(False)

        bottom_content = tk.Frame(bottom_bar, bg=self.SECONDARY_COLOR)
        bottom_content.pack(fill="both", expand=True, padx=20, pady=10)

        ttk.Button(bottom_content, text="📊 Thống kê đơn hàng",
                  command=self._open_invoice_stats, width=20).pack(side="left", padx=5, ipady=8)
        
        tk.Button(bottom_content, text="🚪 ĐĂNG XUẤT", font=("Segoe UI", 9, "bold"),
                 bg="#6b7280", fg="white", bd=0, relief="flat", cursor="hand2",
                 activebackground="#4b5563", activeforeground="white",
                 command=self._logout, padx=15, pady=6).pack(side="right", padx=5)

    def _load(self):
        self.tree.delete(*self.tree.get_children())
        for sp in self.store.list_all():
            self.tree.insert("", "end", values=(sp["MA_VOT"], sp["TEN_VOT"], f"{sp['GIA_BAN']:,}"))

    def _on_select(self, _):
        sel = self.tree.selection()
        if not sel: return
        values = self.tree.item(sel[0])["values"]
        if not values: return
        self.ent_ma.delete(0, tk.END); self.ent_ma.insert(0, values[0])
        self.ent_ten.delete(0, tk.END); self.ent_ten.insert(0, values[1])
        self.ent_gia.delete(0, tk.END); self.ent_gia.insert(0, str(values[2]).replace(",", ""))

    def _add(self):
        if not self.auth.can("create"):
            return messagebox.showwarning("Quyền", "Bạn không có quyền thêm.")
        ma = self.ent_ma.get().strip()
        ten = self.ent_ten.get().strip()
        gia_text = self.ent_gia.get().strip()
        if not ma or not ten or not gia_text:
            return messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập đầy đủ Mã vợt, Tên vợt và Giá bán.")
        
        # Validate MA_VOT format: must start with "VOT" and followed by 4 digits
        import re
        if not re.match(r'^VOT\d{4}$', ma):
            return messagebox.showerror("Lỗi mã vợt", "Mã vợt phải có format: VOT + 4 ký tự số (ví dụ: VOT0001)")
        
        # Check if MA_VOT already exists
        for sp in self.store.list_all():
            if sp.get("MA_VOT") == ma:
                return messagebox.showerror("Mã trùng", f"Mã vợt {ma} đã tồn tại!")
        
        if not gia_text.isdigit():
            return messagebox.showerror("Sai dữ liệu", "Giá bán phải là số nguyên.")
        sp = {"MA_VOT": ma, "TEN_VOT": ten, "GIA_BAN": int(gia_text)}
        self.store.create(sp)
        messagebox.showinfo("Thành công", f"Đã thêm vợt {ma}")
        self._load()
        self.ent_ma.delete(0, tk.END)
        self.ent_ten.delete(0, tk.END)
        self.ent_gia.delete(0, tk.END)

    def _update(self):
        if not self.auth.can("update"):
            return messagebox.showwarning("Quyền", "Bạn không có quyền sửa.")
        sel = self.tree.selection()
        if not sel: return
        ma = self.tree.item(sel[0])["values"][0]
        ten = self.ent_ten.get().strip()
        gia_text = self.ent_gia.get().strip()
        if not ten or not gia_text:
            return messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập đầy đủ thông tin.")
        if not gia_text.isdigit():
            return messagebox.showerror("Sai dữ liệu", "Giá bán phải là số nguyên.")
        fields = {"TEN_VOT": ten, "GIA_BAN": int(gia_text)}
        self.store.update("MA_VOT", ma, fields)
        messagebox.showinfo("Thành công", f"Đã cập nhật vợt {ma}")
        self._load()

    def _delete(self):
        if not self.auth.can("delete"):
            return messagebox.showwarning("Quyền", "Bạn không có quyền xóa.")
        sel = self.tree.selection()
        if not sel: return
        ma = self.tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Xác nhận", f"Bạn chắc chắn muốn xóa vợt {ma}?"):
            self.store.delete("MA_VOT", ma)
            messagebox.showinfo("Thành công", f"Đã xóa vợt {ma}")
            self._load()

    def _logout(self):
        if messagebox.askyesno("Đăng xuất", "Bạn chắc chắn muốn đăng xuất?"):
            self.destroy()
            from main import LoginWindow
            from store import JsonStore
            import os
            base_dir = os.path.join(os.path.dirname(__file__), "data")
            sanpham_file = os.path.join(base_dir, "sanpham_yonex.JSON")
            nhanvien_file = os.path.join(base_dir, "nhanvien.json")
            khachhang_file = os.path.join(base_dir, "khachhang.json")
            store_sp = JsonStore(sanpham_file)
            store_nv = JsonStore(nhanvien_file)
            store_kh = JsonStore(khachhang_file)
            login = LoginWindow(store_nv, store_sp, store_kh)
            login.mainloop()

    def _open_invoice_stats(self):
        win = InvoiceWindow(self.auth, mode="admin")
        win.grab_set()