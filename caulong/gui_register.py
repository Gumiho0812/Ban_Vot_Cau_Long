import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import re

class RegisterWindow(tk.Toplevel):
    def __init__(self, parent, store_kh):
        super().__init__(parent)
        self.title("Đăng ký khách hàng")
        self.geometry("500x600")
        self.configure(bg="#f8fafc")
        self.store_kh = store_kh
        self.resizable(False, False)
        
        # Style
        self.PRIMARY_COLOR = "#1e40af"
        self.SECONDARY_COLOR = "#0f172a"
        self.ACCENT_COLOR = "#f59e0b"
        self.BG_COLOR = "#f8fafc"
        self.CARD_BG = "#ffffff"
        self.TEXT_PRIMARY = "#1e293b"
        self.TEXT_SECONDARY = "#64748b"
        
        self._build()
    
    def _build(self):
        # Header
        header = tk.Frame(self, bg=self.PRIMARY_COLOR, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📝 ĐĂNG KÝ KHÁCH HÀNG MỚI", 
                font=("Segoe UI", 14, "bold"), fg="white", bg=self.PRIMARY_COLOR).pack(pady=15)
        
        # Content
        content = tk.Frame(self, bg=self.BG_COLOR)
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Form frame
        form_frame = tk.Frame(content, bg=self.CARD_BG, relief="solid", bd=1)
        form_frame.pack(fill="both", expand=True)
        
        form_content = tk.Frame(form_frame, bg=self.CARD_BG)
        form_content.pack(fill="both", expand=True, padx=15, pady=15)
        
        # ============ Họ tên ============
        tk.Label(form_content, text="Họ tên:", font=("Segoe UI", 10, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(0, 5))
        self.ent_name = tk.Entry(form_content, font=("Segoe UI", 10), bd=1, relief="solid",
                                bg="#f8fafc", fg=self.TEXT_PRIMARY)
        self.ent_name.pack(fill="x", pady=(0, 12), ipady=6)
        
        # ============ Số điện thoại ============
        tk.Label(form_content, text="Số điện thoại:", font=("Segoe UI", 10, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(0, 5))
        self.ent_phone = tk.Entry(form_content, font=("Segoe UI", 10), bd=1, relief="solid",
                                 bg="#f8fafc", fg=self.TEXT_PRIMARY)
        self.ent_phone.pack(fill="x", pady=(0, 12), ipady=6)
        
        # ============ Địa chỉ ============
        tk.Label(form_content, text="Địa chỉ:", font=("Segoe UI", 10, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(0, 5))
        self.ent_address = tk.Entry(form_content, font=("Segoe UI", 10), bd=1, relief="solid",
                                   bg="#f8fafc", fg=self.TEXT_PRIMARY)
        self.ent_address.pack(fill="x", pady=(0, 12), ipady=6)
        
        # ============ Tên đăng nhập ============
        tk.Label(form_content, text="Tên đăng nhập:", font=("Segoe UI", 10, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(0, 5))
        self.ent_username = tk.Entry(form_content, font=("Segoe UI", 10), bd=1, relief="solid",
                                    bg="#f8fafc", fg=self.TEXT_PRIMARY)
        self.ent_username.pack(fill="x", pady=(0, 12), ipady=6)
        tk.Label(form_content, text="(Ít nhất 5 ký tự, chỉ dùng chữ, số và dấu gạch dưới)", 
                font=("Segoe UI", 8), fg=self.TEXT_SECONDARY, bg=self.CARD_BG).pack(anchor="w", pady=(0, 12))
        
        # ============ Mật khẩu ============
        tk.Label(form_content, text="Mật khẩu:", font=("Segoe UI", 10, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(0, 5))
        self.ent_password = tk.Entry(form_content, show="•", font=("Segoe UI", 10), bd=1, relief="solid",
                                    bg="#f8fafc", fg=self.TEXT_PRIMARY)
        self.ent_password.pack(fill="x", pady=(0, 12), ipady=6)
        tk.Label(form_content, text="(Ít nhất 6 ký tự, bao gồm chữ cái, số và ký tự đặc biệt)", 
                font=("Segoe UI", 8), fg=self.TEXT_SECONDARY, bg=self.CARD_BG).pack(anchor="w", pady=(0, 12))
        
        # ============ Nhập lại mật khẩu ============
        tk.Label(form_content, text="Nhập lại mật khẩu:", font=("Segoe UI", 10, "bold"),
                fg=self.TEXT_PRIMARY, bg=self.CARD_BG).pack(anchor="w", pady=(0, 5))
        self.ent_password_confirm = tk.Entry(form_content, show="•", font=("Segoe UI", 10), bd=1, relief="solid",
                                            bg="#f8fafc", fg=self.TEXT_PRIMARY)
        self.ent_password_confirm.pack(fill="x", pady=(0, 20), ipady=6)
        
        # ============ Buttons ============
        btn_frame = tk.Frame(form_content, bg=self.CARD_BG)
        btn_frame.pack(fill="x", pady=(0, 0))
        
        tk.Button(btn_frame, text="ĐĂNG KÝ", font=("Segoe UI", 11, "bold"),
                 bg=self.PRIMARY_COLOR, fg="white", bd=0, relief="flat", cursor="hand2",
                 activebackground="#1e3a8a", activeforeground="white",
                 command=self._register, padx=20, pady=8).pack(side="left", padx=(0, 10))
        
        tk.Button(btn_frame, text="HỦY", font=("Segoe UI", 11, "bold"),
                 bg="#e5e7eb", fg="#374151", bd=0, relief="flat", cursor="hand2",
                 activebackground="#d1d5db", activeforeground="#1f2937",
                 command=self.destroy, padx=20, pady=8).pack(side="left")
    
    def _validate_input(self):
        """Kiểm tra tính hợp lệ của dữ liệu"""
        name = self.ent_name.get().strip()
        phone = self.ent_phone.get().strip()
        address = self.ent_address.get().strip()
        username = self.ent_username.get().strip()
        password = self.ent_password.get()
        password_confirm = self.ent_password_confirm.get()
        
        # Kiểm tra tên
        if not name:
            messagebox.showerror("Lỗi", "Vui lòng nhập họ tên.")
            return False
        
        # Kiểm tra số điện thoại
        if not phone:
            messagebox.showerror("Lỗi", "Vui lòng nhập số điện thoại.")
            return False
        if not re.match(r"^0\d{9}$", phone):
            messagebox.showerror("Lỗi", "Số điện thoại phải bắt đầu bằng 0 và có 10 chữ số.")
            return False
        
        # Kiểm tra địa chỉ
        if not address:
            messagebox.showerror("Lỗi", "Vui lòng nhập địa chỉ.")
            return False
        
        # Kiểm tra tên đăng nhập
        if not username or len(username) < 5:
            messagebox.showerror("Lỗi", "Tên đăng nhập phải có ít nhất 5 ký tự.")
            return False
        if not re.match(r"^[a-zA-Z0-9_]+$", username):
            messagebox.showerror("Lỗi", "Tên đăng nhập chỉ được dùng chữ cái, số và dấu gạch dưới.")
            return False
        
        # Kiểm tra tên đăng nhập đã tồn tại
        existing = self.store_kh.list_all()
        if any(u.get("tai_khoan", {}).get("TEN_DANG_NHAP") == username for u in existing):
            messagebox.showerror("Lỗi", "Tên đăng nhập này đã được sử dụng. Vui lòng chọn tên khác.")
            return False
        
        # Kiểm tra mật khẩu
        if not password or len(password) < 6:
            messagebox.showerror("Lỗi", "Mật khẩu phải có ít nhất 6 ký tự.")
            return False
        if not re.search(r"[a-zA-Z]", password) or not re.search(r"[0-9]", password) or not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            messagebox.showerror("Lỗi", "Mật khẩu phải bao gồm chữ cái, số và ký tự đặc biệt.")
            return False
        
        # Kiểm tra xác nhận mật khẩu
        if password != password_confirm:
            messagebox.showerror("Lỗi", "Mật khẩu nhập lại không khớp.")
            return False
        
        return True
    
    def _register(self, *args):
        """Đăng ký khách hàng mới"""
        if not self._validate_input():
            return
        
        name = self.ent_name.get().strip()
        phone = self.ent_phone.get().strip()
        address = self.ent_address.get().strip()
        username = self.ent_username.get().strip()
        password = self.ent_password.get()
        
        # Tạo mã khách hàng
        existing = self.store_kh.list_all()
        ma_kh = f"KH{len(existing) + 1:03d}"
        
        # Tạo object khách hàng
        new_customer = {
            "MA_KH": ma_kh,
            "HO_TEN": name,
            "SDT": phone,
            "DIA_CHI": address,
            "tai_khoan": {
                "TEN_DANG_NHAP": username,
                "MAT_KHAU": password
            }
        }
        
        # Lưu vào JSON
        try:
            with open(os.path.join(os.path.dirname(__file__), "data", "khachhang.json"), 
                     'r', encoding='utf-8') as f:
                customers = json.load(f)
            
            customers.append(new_customer)
            
            with open(os.path.join(os.path.dirname(__file__), "data", "khachhang.json"), 
                     'w', encoding='utf-8') as f:
                json.dump(customers, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo("Thành công", 
                              f"Đăng ký thành công!\n\nMã khách hàng: {ma_kh}\nTên đăng nhập: {username}\n\nVui lòng đăng nhập để sử dụng.")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu dữ liệu:\n{str(e)}")
