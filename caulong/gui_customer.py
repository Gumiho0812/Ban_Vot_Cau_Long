import tkinter as tk
from tkinter import ttk, messagebox
import json, os
from datetime import datetime
from gui_invoice import InvoiceWindow   # import giao diện hóa đơn riêng

class CustomerApp(tk.Tk):
    def __init__(self, store, auth):
        super().__init__()
        self.title("YONEX - Chọn vợt cầu lông")
        self.geometry("1200x700")
        self.configure(bg="#f8fafc")
        self.store = store
        self.auth = auth
        self.selected_product = None

        # Modern color scheme
        self.PRIMARY_COLOR = "#1e40af"
        self.SECONDARY_COLOR = "#0f172a"
        self.ACCENT_COLOR = "#f59e0b"
        self.BG_COLOR = "#f8fafc"
        self.CARD_BG = "#ffffff"
        self.TEXT_PRIMARY = "#1e293b"
        self.TEXT_SECONDARY = "#64748b"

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

        style.configure("Custom.TEntry",
                        fieldbackground="#ffffff",
                        foreground=self.TEXT_PRIMARY,
                        font=("Segoe UI", 10),
                        borderwidth=1,
                        relief="solid")

        self._build()
        self.cart = []  # Shopping cart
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
        tk.Label(info_frame, text=f"Khách hàng: {self.auth.current.get('HO_TEN', 'Unknown')}", 
                font=("Segoe UI", 9), fg="#e0e7ff", bg=self.PRIMARY_COLOR).pack(side="left")
        
        tk.Label(header_content, text="🛒 CHỌN VỢT YONEX & LINING", 
                font=("Segoe UI", 18, "bold"), fg="white", bg=self.PRIMARY_COLOR).pack(anchor="w")

        # Main content
        main_frame = tk.Frame(self, bg=self.BG_COLOR)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Filter panel
        filter_panel = tk.Frame(main_frame, bg=self.CARD_BG, relief="solid", bd=1)
        filter_panel.pack(fill="x", padx=(0, 10), pady=(0, 15))
        
        filter_content = tk.Frame(filter_panel, bg=self.CARD_BG)
        filter_content.pack(fill="x", padx=15, pady=10)
        
        tk.Label(filter_content, text="🔍 Lọc sản phẩm:", font=("Segoe UI", 10, "bold"),
                fg=self.PRIMARY_COLOR, bg=self.CARD_BG).pack(side="left", padx=(0, 15))
        
        tk.Label(filter_content, text="Hãng vợt:", font=("Segoe UI", 9),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(side="left", padx=(0, 5))
        
        self.cbo_brand = ttk.Combobox(filter_content,
                                      values=["Tất cả", "Yonex", "Lining"],
                                      state="readonly", width=12)
        self.cbo_brand.current(0)
        self.cbo_brand.pack(side="left", padx=(0, 15))
        self.cbo_brand.bind("<<ComboboxSelected>>", self._filter_products)
        
        tk.Label(filter_content, text="Phong cách chơi:", font=("Segoe UI", 9),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(side="left", padx=(0, 5))
        
        self.cbo_style = ttk.Combobox(filter_content, 
                                      values=["Tất cả", "Tấn công", "Phản tạt", "Tốc độ", "Kiểm soát", "Công thủ", "Thủ", "Đa năng"],
                                      state="readonly", width=15)
        self.cbo_style.current(0)
        self.cbo_style.pack(side="left", padx=(0, 20))
        self.cbo_style.bind("<<ComboboxSelected>>", self._filter_products)
        
        tk.Label(filter_content, text="Giá:", font=("Segoe UI", 9),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(side="left", padx=(0, 5))
        
        self.cbo_price = ttk.Combobox(filter_content,
                                      values=["Tất cả", "Dưới 1M", "1M - 2M", "2M - 3M", "Trên 3M"],
                                      state="readonly", width=15)
        self.cbo_price.current(0)
        self.cbo_price.pack(side="left")
        self.cbo_price.bind("<<ComboboxSelected>>", self._filter_products)

        # Left - Products list
        left_panel = tk.Frame(main_frame, bg=self.CARD_BG, relief="solid", bd=1)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(left_panel, text="📦 Danh sách vợt cầu lông (Yonex & Lining)", font=("Segoe UI", 12, "bold"),
                fg=self.PRIMARY_COLOR, bg=self.CARD_BG).pack(fill="x", padx=15, pady=10, ipady=5)

        tree_frame = tk.Frame(left_panel, bg=self.CARD_BG)
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.tree = ttk.Treeview(tree_frame, columns=("MA_VOT","TEN_VOT","GIA_BAN"), 
                                show="headings", height=15, style="Treeview")
        self.tree.heading("MA_VOT", text="Mã vợt")
        self.tree.heading("TEN_VOT", text="Tên sản phẩm")
        self.tree.heading("GIA_BAN", text="Giá (VNĐ)")
        self.tree.column("MA_VOT", width=90, anchor="center")
        self.tree.column("TEN_VOT", width=350, anchor="w")
        self.tree.column("GIA_BAN", width=120, anchor="e")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # Right - Product details
        right_panel = tk.Frame(main_frame, bg=self.CARD_BG, relief="solid", bd=1, width=350)
        right_panel.pack(side="right", fill="both", padx=(10, 0))
        right_panel.pack_propagate(False)

        tk.Label(right_panel, text="ℹ️ Thông tin chi tiết", font=("Segoe UI", 12, "bold"),
                fg=self.PRIMARY_COLOR, bg=self.CARD_BG).pack(fill="x", padx=15, pady=10, ipady=5)

        info_frame = tk.Frame(right_panel, bg=self.CARD_BG)
        info_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.lbl_ma = tk.Label(info_frame, text="Mã vợt: -", font=("Segoe UI", 10, "bold"),
                               fg=self.TEXT_PRIMARY, bg=self.CARD_BG, justify="left", wraplength=300)
        self.lbl_ma.pack(anchor="w", pady=8)
        
        self.lbl_ten = tk.Label(info_frame, text="Tên vợt: -", font=("Segoe UI", 10, "bold"),
                               fg=self.TEXT_PRIMARY, bg=self.CARD_BG, justify="left", wraplength=300)
        self.lbl_ten.pack(anchor="w", pady=8)
        
        self.lbl_gia = tk.Label(info_frame, text="Giá bán: -", font=("Segoe UI", 11, "bold"),
                               fg=self.ACCENT_COLOR, bg=self.CARD_BG, justify="left")
        self.lbl_gia.pack(anchor="w", pady=8)
        
        self.lbl_kt = tk.Label(info_frame, text="Kỹ thuật: -", font=("Segoe UI", 9),
                               fg=self.TEXT_SECONDARY, bg=self.CARD_BG, justify="left", wraplength=300)
        self.lbl_kt.pack(anchor="w", pady=4)
        
        self.lbl_hang = tk.Label(info_frame, text="Hãng: -", font=("Segoe UI", 9),
                                fg=self.TEXT_SECONDARY, bg=self.CARD_BG, justify="left", wraplength=300)
        self.lbl_hang.pack(anchor="w", pady=4)

        # Action buttons
        btn_frame = tk.Frame(right_panel, bg=self.CARD_BG)
        btn_frame.pack(fill="x", padx=15, pady=10, ipady=5)

        tk.Button(btn_frame, text="🛍️ THÊM VÀO GIỎ HÀNG", font=("Segoe UI", 9, "bold"),
                 bg=self.ACCENT_COLOR, fg="white", bd=0, relief="flat", cursor="hand2",
                 activebackground="#d97706", activeforeground="white",
                 command=self._add_to_cart, pady=8).pack(fill="x", pady=(0, 5), ipady=6)

        tk.Button(btn_frame, text="🛒 XEM GIỎ HÀNG", font=("Segoe UI", 9, "bold"),
                 bg="#8b5cf6", fg="white", bd=0, relief="flat", cursor="hand2",
                 activebackground="#7c3aed", activeforeground="white",
                 command=self._view_cart, pady=8).pack(fill="x", pady=(0, 5), ipady=6)

        tk.Button(btn_frame, text="📄 XEM HÓA ĐƠN", font=("Segoe UI", 9, "bold"),
                 bg=self.PRIMARY_COLOR, fg="white", bd=0, relief="flat", cursor="hand2",
                 activebackground="#1e3a8a", activeforeground="white",
                 command=self._open_invoice_window, pady=8).pack(fill="x", ipady=6)

        # Cart label
        self.cart_label = tk.Label(right_panel, text="🛒 Giỏ hàng: 0 vợt", font=("Segoe UI", 9, "bold"),
                                  fg=self.ACCENT_COLOR, bg=self.CARD_BG)
        self.cart_label.pack(padx=15, pady=(0, 10))

        # Footer
        footer = tk.Frame(self, bg=self.SECONDARY_COLOR, height=50)
        footer.pack(fill="x")
        footer.pack_propagate(False)

        footer_content = tk.Frame(footer, bg=self.SECONDARY_COLOR)
        footer_content.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(footer_content, text="Chọn sản phẩm từ danh sách bên trái để xem chi tiết",
                font=("Segoe UI", 9), fg="#cbd5e1", bg=self.SECONDARY_COLOR).pack(anchor="w", side="left")

        tk.Button(footer_content, text="🚪 ĐĂNG XUẤT", font=("Segoe UI", 9, "bold"),
                 bg="#6b7280", fg="white", bd=0, relief="flat", cursor="hand2",
                 activebackground="#4b5563", activeforeground="white",
                 command=self._logout, padx=15, pady=6).pack(side="right")

    def _load(self):
        self.tree.delete(*self.tree.get_children())
        for sp in self.store.list_all():
            self.tree.insert("", "end", values=(sp["MA_VOT"], sp["TEN_VOT"], f"{sp['GIA_BAN']:,}"))
    
    def _filter_products(self, _=None):
        """Filter products by brand, playing style and price"""
        self.tree.delete(*self.tree.get_children())
        
        brand_filter = self.cbo_brand.get()
        style_filter = self.cbo_style.get()
        price_filter = self.cbo_price.get()
        
        for sp in self.store.list_all():
            # Check brand filter
            if brand_filter != "Tất cả":
                ma_vot = sp.get("MA_VOT", "")
                if brand_filter == "Yonex" and not ma_vot.startswith("YON"):
                    continue
                elif brand_filter == "Lining" and not ma_vot.startswith("LIN"):
                    continue
            
            # Check style filter
            if style_filter != "Tất cả":
                if sp.get("PHONG_CACH_CHOI", "Đa năng") != style_filter:
                    continue
            
            # Check price filter
            gia = sp.get("GIA_BAN", 0)
            if price_filter == "Dưới 1M":
                if gia >= 1000000:
                    continue
            elif price_filter == "1M - 2M":
                if gia < 1000000 or gia >= 2000000:
                    continue
            elif price_filter == "2M - 3M":
                if gia < 2000000 or gia >= 3000000:
                    continue
            elif price_filter == "Trên 3M":
                if gia < 3000000:
                    continue
            
            self.tree.insert("", "end", values=(sp["MA_VOT"], sp["TEN_VOT"], f"{sp['GIA_BAN']:,}"))

    def _on_select(self, _):
        sel = self.tree.selection()
        if not sel: return
        values = self.tree.item(sel[0])["values"]
        ma = values[0]
        for sp in self.store.list_all():
            if sp["MA_VOT"] == ma:
                self.selected_product = sp
                self.lbl_ma.config(text=f"Mã vợt: {sp['MA_VOT']}")
                self.lbl_ten.config(text=f"Tên vợt: {sp['TEN_VOT']}")
                self.lbl_gia.config(text=f"Giá bán: {sp['GIA_BAN']:,} VNĐ")
                self.lbl_kt.config(text=f"Kỹ thuật: {sp.get('MO_TA_KT', '-')}")
                self.lbl_hang.config(text=f"Hãng: {sp.get('hang_san_xuat', {}).get('TEN_HANG', '-')}")
                self.lbl_ton.config(text=f"Tồn kho: {sp.get('ton_kho', {}).get('SO_LUONG_TON', '-')}")
                break

    def _add_to_cart(self):
        if not self.selected_product:
            return messagebox.showwarning("Chưa chọn", "Vui lòng chọn một sản phẩm để thêm vào giỏ.")
        
        # Check if product already in cart
        for item in self.cart:
            if item["MA_VOT"] == self.selected_product["MA_VOT"]:
                item["SO_LUONG"] += 1
                self._update_cart_label()
                messagebox.showinfo("Thành công", f"Đã thêm {self.selected_product['TEN_VOT']} vào giỏ hàng")
                return
        
        # Add new item to cart
        self.cart.append({
            "MA_VOT": self.selected_product["MA_VOT"],
            "TEN_VOT": self.selected_product["TEN_VOT"],
            "GIA_BAN": self.selected_product["GIA_BAN"],
            "SO_LUONG": 1
        })
        self._update_cart_label()
        messagebox.showinfo("Thành công", f"Đã thêm {self.selected_product['TEN_VOT']} vào giỏ hàng")

    def _update_cart_label(self):
        total = sum(item["SO_LUONG"] for item in self.cart)
        self.cart_label.config(text=f"🛒 Giỏ hàng: {total} vợt")

    def _view_cart(self):
        if not self.cart:
            return messagebox.showinfo("Giỏ hàng trống", "Giỏ hàng của bạn chưa có sản phẩm nào.")
        
        cart_text = "GIỎ HÀNG CỦA BẠN\n" + "="*50 + "\n\n"
        total_price = 0
        for item in self.cart:
            subtotal = item["GIA_BAN"] * item["SO_LUONG"]
            total_price += subtotal
            cart_text += f"{item['MA_VOT']} - {item['TEN_VOT']}\n"
            cart_text += f"  {item['SO_LUONG']} x {item['GIA_BAN']:,} = {subtotal:,} VNĐ\n\n"
        
        phi_vc = 20000
        tong = total_price + phi_vc
        cart_text += "="*50 + "\n"
        cart_text += f"Tổng sản phẩm: {total_price:,} VNĐ\n"
        cart_text += f"Phí vận chuyển: {phi_vc:,} VNĐ\n"
        cart_text += f"TỔNG CỘNG: {tong:,} VNĐ"
        
        if messagebox.askyesno("Giỏ hàng", cart_text + "\n\nBạn muốn thanh toán giỏ hàng này?"):
            self._checkout()

    def _checkout(self):
        if not self.cart:
            return messagebox.showwarning("Lỗi", "Giỏ hàng trống!")
        
        dh_file = os.path.join(os.path.dirname(__file__), "data", "donhang.json")
        if not os.path.exists(dh_file):
            with open(dh_file, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)

        with open(dh_file, "r", encoding="utf-8") as f:
            don_hang = json.load(f)

        ma_dh = f"DH{len(don_hang)+1:03}"
        ngay_dat = datetime.now().strftime("%Y-%m-%d")
        phi_vc = 20000
        
        # Calculate total
        total_product = sum(item["GIA_BAN"] * item["SO_LUONG"] for item in self.cart)
        tong = total_product + phi_vc

        kh = self.auth.current
        thong_tin_kh = {
            "MA_KH": kh.get("MA_KH", "KH000"),
            "HO_TEN": kh.get("HO_TEN", "Khách chưa rõ"),
            "SDT": kh.get("SDT", "Chưa có")
        }

        # Create order with all items in cart
        san_pham_dat = []
        for item in self.cart:
            san_pham_dat.append({
                "MA_VOT": item["MA_VOT"],
                "TEN_VOT": item["TEN_VOT"],
                "SO_LUONG": item["SO_LUONG"],
                "DON_GIA_BAN": item["GIA_BAN"],
                "THANH_TIEN": item["GIA_BAN"] * item["SO_LUONG"]
            })

        dh = {
            "MA_DH": ma_dh,
            "NGAY_DAT": ngay_dat,
            "TONG_TIEN": tong,
            "TRANG_THAI_DH": "Đang giao",
            "PHI_VAN_CHUYEN": phi_vc,
            "khach_hang": thong_tin_kh,
            "nhan_vien_ban": {},
            "san_pham_dat": san_pham_dat
        }

        don_hang.append(dh)
        with open(dh_file, "w", encoding="utf-8") as f:
            json.dump(don_hang, f, ensure_ascii=False, indent=2)

        messagebox.showinfo("Thanh toán thành công",
            f"Đơn hàng {ma_dh} đã được tạo\n\nSố lượng vợt: {len(self.cart)}\nTổng tiền: {tong:,} VNĐ\nTrạng thái: Đang giao")
        
        self.cart = []
        self._update_cart_label()

    def _buy(self):
        # Old single purchase method - now redirects to cart
        self._add_to_cart()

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

    def _open_invoice_window(self):
        win = InvoiceWindow(self.auth, mode="customer")
        win.grab_set()