import tkinter as tk
from tkinter import ttk, messagebox
import json, os

class InvoiceWindow(tk.Toplevel):
    def __init__(self, auth, mode="customer"):
        super().__init__()
        self.title("📄 YONEX - Quản lý hóa đơn")
        self.geometry("1100x650")
        self.configure(bg="#f8fafc")
        self.auth = auth
        self.mode = mode

        # Color scheme
        self.PRIMARY_COLOR = "#1e40af"
        self.SECONDARY_COLOR = "#0f172a"
        self.ACCENT_COLOR = "#f59e0b"
        self.BG_COLOR = "#f8fafc"
        self.CARD_BG = "#ffffff"
        self.TEXT_PRIMARY = "#1e293b"
        self.TEXT_SECONDARY = "#64748b"
        self.SUCCESS_COLOR = "#10b981"

        style = ttk.Style(self)
        style.theme_use('default')

        # Treeview
        style.configure("Treeview",
                        background="#ffffff",
                        foreground=self.TEXT_PRIMARY,
                        fieldbackground="#ffffff",
                        rowheight=28,
                        borderwidth=1,
                        relief="solid",
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background=self.PRIMARY_COLOR,
                        foreground="white",
                        font=("Segoe UI", 10, "bold"),
                        borderwidth=0)
        style.map("Treeview", background=[('selected', '#1e40af')], foreground=[('selected', 'white')])

        # Combobox
        style.configure("TCombobox", fieldbackground="#ffffff", font=("Segoe UI", 10))

        self._build()
        self._load_orders()

    def _build(self):
        # Header
        header = tk.Frame(self, bg=self.PRIMARY_COLOR, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = tk.Frame(header, bg=self.PRIMARY_COLOR)
        header_content.pack(fill="both", expand=True, padx=20, pady=12)
        
        tk.Label(header_content, text="📦 QUẢN LÝ HÓA ĐƠN", 
                font=("Segoe UI", 16, "bold"), fg="white", bg=self.PRIMARY_COLOR).pack(anchor="w")

        # Main content
        main_frame = tk.Frame(self, bg=self.BG_COLOR)
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        # Filter frame
        filter_frame = tk.Frame(main_frame, bg=self.CARD_BG, relief="solid", bd=1)
        filter_frame.pack(fill="x", pady=(0, 10))

        filter_content = tk.Frame(filter_frame, bg=self.CARD_BG)
        filter_content.pack(fill="x", padx=15, pady=10)

        tk.Label(filter_content, text="Lọc trạng thái:", font=("Segoe UI", 10, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(side="left", padx=(0, 10))

        self.cbo_filter = ttk.Combobox(filter_content,
                                       values=["Tất cả", "Đang giao", "Đã giao", "Đã hủy"],
                                       state="readonly", width=25)
        self.cbo_filter.current(0)
        self.cbo_filter.pack(side="left", padx=(0, 10))
        self.cbo_filter.bind("<<ComboboxSelected>>", self._filter_orders)

        # Content area
        content = tk.Frame(main_frame, bg=self.BG_COLOR)
        content.pack(fill="both", expand=True)

        # Left - Table
        table_frame = tk.Frame(content, bg=self.CARD_BG, relief="solid", bd=1)
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(table_frame, text="📋 Danh sách hóa đơn", font=("Segoe UI", 11, "bold"),
                fg=self.PRIMARY_COLOR, bg=self.CARD_BG).pack(fill="x", padx=12, pady=8, ipady=4)

        tree_container = tk.Frame(table_frame, bg=self.CARD_BG)
        tree_container.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.tree = ttk.Treeview(tree_container,
                                 columns=("MA_DH", "NGAY_DAT", "TONG_TIEN", "TRANG_THAI_DH"),
                                 show="headings", height=15)
        self.tree.heading("MA_DH", text="Mã đơn")
        self.tree.heading("NGAY_DAT", text="Ngày đặt")
        self.tree.heading("TONG_TIEN", text="Tổng tiền (VNĐ)")
        self.tree.heading("TRANG_THAI_DH", text="Trạng thái")
        self.tree.column("MA_DH", width=80, anchor="center")
        self.tree.column("NGAY_DAT", width=100, anchor="center")
        self.tree.column("TONG_TIEN", width=130, anchor="e")
        self.tree.column("TRANG_THAI_DH", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Right - Details
        detail_frame = tk.Frame(content, bg=self.CARD_BG, relief="solid", bd=1, width=380)
        detail_frame.pack(side="right", fill="both", padx=(10, 0))
        detail_frame.pack_propagate(False)

        tk.Label(detail_frame, text="📝 Chi tiết hóa đơn", font=("Segoe UI", 11, "bold"),
                fg=self.PRIMARY_COLOR, bg=self.CARD_BG).pack(fill="x", padx=12, pady=8, ipady=4)

        detail_content = tk.Frame(detail_frame, bg=self.CARD_BG)
        detail_content.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.lbl_info = tk.Label(detail_content, text="Chọn hóa đơn để xem chi tiết",
                                font=("Segoe UI", 9), fg=self.TEXT_SECONDARY, bg=self.CARD_BG,
                                justify="left", wraplength=350)
        self.lbl_info.pack(anchor="nw", fill="both", expand=True, ipady=5)

        # Bottom buttons
        bottom_frame = tk.Frame(self, bg=self.SECONDARY_COLOR, height=60)
        bottom_frame.pack(fill="x")
        bottom_frame.pack_propagate(False)

        btn_container = tk.Frame(bottom_frame, bg=self.SECONDARY_COLOR)
        btn_container.pack(fill="both", expand=True, padx=15, pady=10)

        tk.Button(btn_container, text="🗑️ HỦY ĐƠN", font=("Segoe UI", 9, "bold"),
                 bg="#ef4444", fg="white", bd=0, relief="flat", cursor="hand2",
                 activebackground="#dc2626", activeforeground="white",
                 command=self._cancel_order, padx=20, pady=8).pack(side="left", padx=5)

        tk.Button(btn_container, text="💾 XUẤT HÓA ĐƠN", font=("Segoe UI", 9, "bold"),
                 bg=self.SUCCESS_COLOR, fg="white", bd=0, relief="flat", cursor="hand2",
                 activebackground="#059669", activeforeground="white",
                 command=self._export_invoice, padx=20, pady=8).pack(side="left", padx=5)

        if self.mode == "admin":
            tk.Button(btn_container, text="📊 THỐNG KÊ", font=("Segoe UI", 9, "bold"),
                     bg=self.ACCENT_COLOR, fg="white", bd=0, relief="flat", cursor="hand2",
                     activebackground="#d97706", activeforeground="white",
                     command=self._show_statistics, padx=20, pady=8).pack(side="left", padx=5)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _load_orders(self):
        self.tree.delete(*self.tree.get_children())
        try:
            dh_file = os.path.join(os.path.dirname(__file__), "data", "donhang.json")
            with open(dh_file, "r", encoding="utf-8") as f:
                don_hang = json.load(f)
        except:
            don_hang = []

        for dh in don_hang:
            if self.mode == "customer":
                ma_kh = self.auth.current.get("MA_KH", "")
                if dh.get("khach_hang", {}).get("MA_KH") != ma_kh:
                    continue
            self.tree.insert("", "end", iid=dh["MA_DH"],
                             values=(dh["MA_DH"], dh["NGAY_DAT"], f"{dh['TONG_TIEN']:,}", dh["TRANG_THAI_DH"]))

    def _filter_orders(self, _):
        selected = self.cbo_filter.get()
        self.tree.delete(*self.tree.get_children())
        try:
            dh_file = os.path.join(os.path.dirname(__file__), "data", "donhang.json")
            with open(dh_file, "r", encoding="utf-8") as f:
                don_hang = json.load(f)
        except:
            don_hang = []

        for dh in don_hang:
            if self.mode == "customer":
                ma_kh = self.auth.current.get("MA_KH", "")
                if dh.get("khach_hang", {}).get("MA_KH") != ma_kh:
                    continue
            if selected != "Tất cả" and dh["TRANG_THAI_DH"] != selected:
                continue
            self.tree.insert("", "end", iid=dh["MA_DH"],
                             values=(dh["MA_DH"], dh["NGAY_DAT"], f"{dh['TONG_TIEN']:,}", dh["TRANG_THAI_DH"]))

    def _on_select(self, _):
        sel = self.tree.selection()
        if not sel: return
        ma_dh = sel[0]
        try:
            dh_file = os.path.join(os.path.dirname(__file__), "data", "donhang.json")
            with open(dh_file, "r", encoding="utf-8") as f:
                don_hang = json.load(f)
            for dh in don_hang:
                if dh["MA_DH"] == ma_dh:
                    ten_kh = dh.get("khach_hang", {}).get("HO_TEN", "Unknown")
                    text = f"Khách hàng: {ten_kh}\n"
                    text += f"Mã ĐH: {ma_dh}\n"
                    text += f"Ngày: {dh['NGAY_DAT']}\n"
                    text += f"Tổng: {dh['TONG_TIEN']:,} VNĐ\n"
                    text += f"Trạng thái: {dh['TRANG_THAI_DH']}\n"
                    text += f"Vận chuyển: {dh['PHI_VAN_CHUYEN']:,} VNĐ\n"
                    text += "─" * 22 + "\n"
                    text += "Sản phẩm:\n"
                    for sp in dh.get("san_pham_dat", []):
                        text += f"{sp['MA_VOT']} x{sp['SO_LUONG']}\n"
                        text += f"  {sp['TEN_VOT']}\n"
                        text += f"  {sp['THANH_TIEN']:,} VNĐ\n"
                    self.lbl_info.config(text=text)
                    break
        except:
            self.lbl_info.config(text="Không thể đọc chi tiết hóa đơn.")

    def _cancel_order(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showwarning("Chưa chọn", "Vui lòng chọn một hóa đơn để hủy.")
        ma_dh = sel[0]
        try:
            dh_file = os.path.join(os.path.dirname(__file__), "data", "donhang.json")
            with open(dh_file, "r", encoding="utf-8") as f:
                don_hang = json.load(f)
            for dh in don_hang:
                if dh["MA_DH"] == ma_dh:
                    if dh["TRANG_THAI_DH"] == "Đã hủy":
                        return messagebox.showinfo("Thông báo", "Đơn hàng này đã bị hủy trước đó.")
                    if dh["TRANG_THAI_DH"] == "Đã giao":
                        return messagebox.showinfo("Thông báo", "Không thể hủy đơn hàng đã giao.")
                    dh["TRANG_THAI_DH"] = "Đã hủy"
                    break
            with open(dh_file, "w", encoding="utf-8") as f:
                json.dump(don_hang, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Thành công", f"Đơn hàng {ma_dh} đã được hủy.")
            self._filter_orders(None)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể hủy đơn hàng: {e}")

    def _export_invoice(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showwarning("Chưa chọn", "Vui lòng chọn một hóa đơn để xuất.")
        ma_dh = sel[0]
        try:
            dh_file = os.path.join(os.path.dirname(__file__), "data", "donhang.json")
            with open(dh_file, "r", encoding="utf-8") as f:
                don_hang = json.load(f)
            for dh in don_hang:
                if dh["MA_DH"] == ma_dh:
                    filename = os.path.join(os.path.dirname(__file__), "data", f"hoadon_{ma_dh}.json")
                    with open(filename, "w", encoding="utf-8") as f_out:
                        json.dump(dh, f_out, ensure_ascii=False, indent=2)
                    messagebox.showinfo("Xuất hóa đơn", f"Hóa đơn {ma_dh} đã được lưu vào file:\n{filename}")
                    break
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xuất hóa đơn: {e}")

    def _show_statistics(self):
        """Thống kê doanh số cho admin"""
        try:
            dh_file = os.path.join(os.path.dirname(__file__), "data", "donhang.json")
            with open(dh_file, "r", encoding="utf-8") as f:
                don_hang = json.load(f)
        except:
            return messagebox.showerror("Lỗi", "Không thể tải dữ liệu hóa đơn.")

        tong_doanh_thu = 0
        tong_don = 0
        don_da_giao = 0
        don_dang_giao = 0
        don_da_huy = 0
        san_pham_ban = {}
        don_hang_list = []

        for dh in don_hang:
            tong_don += 1
            tong_doanh_thu += dh.get("TONG_TIEN", 0)
            
            trang_thai = dh.get("TRANG_THAI_DH", "Đang giao")
            if trang_thai == "Đã giao":
                don_da_giao += 1
            elif trang_thai == "Đang giao":
                don_dang_giao += 1
            elif trang_thai == "Đã hủy":
                don_da_huy += 1

            for sp in dh.get("san_pham_dat", []):
                ten = sp.get("TEN_VOT", "Unknown")
                so_luong = sp.get("SO_LUONG", 1)
                if ten not in san_pham_ban:
                    san_pham_ban[ten] = 0
                san_pham_ban[ten] += so_luong
            
            ten_kh = dh.get("khach_hang", {}).get("HO_TEN", "Unknown")
            don_hang_list.append(f"{dh['MA_DH']} ({ten_kh})")

        stats_text = f"""
📊 THỐNG KÊ DOANH SỐ

📦 TỔNG QUÁT:
  • Tổng đơn hàng: {tong_don}
  • Tổng doanh thu: {tong_doanh_thu:,} VNĐ
  • Giá trị trung bình/đơn: {int(tong_doanh_thu/tong_don) if tong_don > 0 else 0:,} VNĐ

📋 TRẠNG THÁI ĐƠN HÀNG:
  • Đã giao: {don_da_giao} đơn
  • Đang giao: {don_dang_giao} đơn
  • Đã hủy: {don_da_huy} đơn

🏆 TOP SẢN PHẨM BÁN CHẠY:
"""
        sorted_sp = sorted(san_pham_ban.items(), key=lambda x: x[1], reverse=True)
        for i, (ten, so_luong) in enumerate(sorted_sp[:5], 1):
            stats_text += f"  {i}. {ten}: {so_luong} cái\n"
        
        stats_text += f"\n📝 DANH SÁCH HÓA ĐƠN (KÈM TÊN KHÁCH HÀNG):\n"
        for dh_info in don_hang_list:
            stats_text += f"  • {dh_info}\n"

        messagebox.showinfo("Thống kê doanh sỏ", stats_text)