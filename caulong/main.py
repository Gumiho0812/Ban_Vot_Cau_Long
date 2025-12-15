import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from store import JsonStore
from auth import Auth
from gui_admin import AdminApp
from gui_customer import CustomerApp
from gui_register import RegisterWindow

class LoginWindow(tk.Tk):
    def __init__(self, store_nv, store_sp, store_kh):
        super().__init__()
        self.title("Yonex Badminton - Hệ thống quản lý bán vợt")
        self.geometry("520x600")
        self.configure(bg="#ffffff")
        self.store_nv = store_nv
        self.store_sp = store_sp
        self.store_kh = store_kh
        self.auth = Auth(store_nv, store_kh)
        
        # Style
        style = ttk.Style(self)
        style.theme_use('default')
        style.configure("Header.TLabel", background="#1e40af", foreground="white", font=("Segoe UI", 28, "bold"))
        style.configure("Subtitle.TLabel", background="#ffffff", foreground="#64748b", font=("Segoe UI", 11))
        style.configure("Login.TButton", font=("Segoe UI", 11, "bold"))
        style.map("Login.TButton", background=[('active', '#1e40af')])
        
        self._build()

    def _build(self):
        # Header với gradient effect
        header = tk.Frame(self, bg="#1e40af", height=120)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Tiêu đề với ảnh
        top_content = tk.Frame(header, bg="#1e40af")
        top_content.pack(expand=True)

        # Thêm ảnh 1.png
        try:
            img_path = os.path.join(os.path.dirname(__file__), "IMG", "1.png")
            img = Image.open(img_path)
            img = img.resize((60, 60), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(img)
            img_label = tk.Label(top_content, image=self.photo, bg="#1e40af")
            img_label.pack(side="left", padx=15)
        except Exception as e:
            pass

        text_frame = tk.Frame(top_content, bg="#1e40af")
        text_frame.pack(side="left", padx=(0, 15))
        tk.Label(text_frame, text="YONEX", font=("Segoe UI", 24, "bold"), fg="white", bg="#1e40af").pack(anchor="w")
        tk.Label(text_frame, text="Badminton Management", font=("Segoe UI", 10), fg="#e0e7ff", bg="#1e40af").pack(anchor="w")

        # Content Frame
        content = tk.Frame(self, bg="#ffffff")
        content.pack(fill="both", expand=True, padx=40, pady=30)

        # Khung đăng nhập
        frm = tk.LabelFrame(content, text="🔐 Đăng nhập", font=("Segoe UI", 12, "bold"), 
                           fg="#1e40af", bg="#ffffff", bd=1, highlightcolor="#1e40af")
        frm.pack(fill="x", pady=(20, 0))

        # Entry fields with better styling
        tk.Label(frm, text="Tên đăng nhập:", font=("Segoe UI", 10), fg="#1e40af", bg="#ffffff").pack(anchor="w", padx=15, pady=(15, 5))
        self.ent_user = tk.Entry(frm, font=("Segoe UI", 10), bd=1, relief="solid", bg="#f8fafc", fg="#1e1e1e")
        self.ent_user.pack(fill="x", padx=15, pady=(0, 12), ipady=6)
        self.ent_user.bind("<Return>", lambda e: self.on_login())
        
        tk.Label(frm, text="Mật khẩu:", font=("Segoe UI", 10), fg="#1e40af", bg="#ffffff").pack(anchor="w", padx=15, pady=(5, 5))
        self.ent_pass = tk.Entry(frm, show="•", font=("Segoe UI", 10), bd=1, relief="solid", bg="#f8fafc", fg="#1e1e1e")
        self.ent_pass.pack(fill="x", padx=15, pady=(0, 15), ipady=6)
        self.ent_pass.bind("<Return>", lambda e: self.on_login())

        # Login Button
        btn_login = tk.Button(frm, text="ĐĂNG NHẬP", font=("Segoe UI", 11, "bold"), 
                             bg="#1e40af", fg="white", bd=0, relief="flat", cursor="hand2",
                             activebackground="#1e3a8a", activeforeground="white",
                             command=self.on_login, pady=10)
        btn_login.pack(fill="x", padx=15, pady=(0, 10))
        
        # Register Button
        btn_register = tk.Button(frm, text="ĐĂNG KÝ KHÁCH HÀNG MỚI", font=("Segoe UI", 10, "bold"),
                                bg="#f59e0b", fg="white", bd=0, relief="flat", cursor="hand2",
                                activebackground="#d97706", activeforeground="white",
                                command=self.on_register, pady=8)
        btn_register.pack(fill="x", padx=15, pady=(0, 15))

        # Footer
        footer = tk.Label(content, text="© 2025 DT CREATIVE HOUSE - Yonex Badminton", 
                         font=("Segoe UI", 8), fg="#94a3b8", bg="#ffffff")
        footer.pack(pady=(20, 0))

    def on_login(self):
        username = self.ent_user.get().strip()
        password = self.ent_pass.get().strip()
        if not username or not password:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.")
            return

        if self.auth.login(username, password):
            role = self.auth.role()
            name = self.auth.current.get("HO_TEN", username)
            messagebox.showinfo("Thành công", f"Xin chào {name} ({role})")
            self.destroy()
            if self.auth.loai_tai_khoan == "nhanvien":
                app = AdminApp(self.store_sp, self.auth)
            else:
                app = CustomerApp(self.store_sp, self.auth)
            app.mainloop()
        else:
            messagebox.showerror("Lỗi", "Sai tên đăng nhập hoặc mật khẩu")
    
    def on_register(self):
        """Mở cửa sổ đăng ký khách hàng"""
        RegisterWindow(self, self.store_kh)

def main():
    try:
        base_dir = os.path.join(os.path.dirname(__file__), "data")
        
        # Kiểm tra và tạo file nếu cần
        sanpham_file = os.path.join(base_dir, "sanpham_yonex.JSON")
        nhanvien_file = os.path.join(base_dir, "nhanvien.json")
        khachhang_file = os.path.join(base_dir, "khachhang.json")
        
        store_sp = JsonStore(sanpham_file)
        store_nv = JsonStore(nhanvien_file)
        store_kh = JsonStore(khachhang_file)
        
        # Kiểm tra dữ liệu tồn tại
        if not store_sp.list_all():
            messagebox.showwarning("Cảnh báo", "Không có dữ liệu sản phẩm. Vui lòng thêm sản phẩm trước.")
        
        login = LoginWindow(store_nv, store_sp, store_kh)
        login.mainloop()
    except Exception as e:
        import traceback
        messagebox.showerror("Lỗi khởi động", f"Không thể khởi động ứng dụng:\n{str(e)}\n\n{traceback.format_exc()}")

if __name__ == "__main__":
    main()
