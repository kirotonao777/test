"""登录界面模块"""
import tkinter as tk
from tkinter import ttk, messagebox
import traceback

from src.config import load_config, save_config, test_connection, get_connection
from src.db_manager import DBManager
from src.styles import apply_theme, BG, SURFACE, SPACE_SM, SPACE_MD, SPACE_LG, SPACE_XL


class LoginWindow:
    """登录窗口：数据库连接配置 + 管理员登录"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("宿舍管理系统 - 登录")
        self.root.geometry("500x630")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        apply_theme(self.root)
        self._center_window()
        self._build_ui()
        self._load_saved_config()

    def _center_window(self):
        self.root.update_idletasks()
        w, h = 500, 630
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # ===== 顶部品牌区 =====
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=SPACE_XL, pady=(SPACE_LG, SPACE_SM))

        tk.Label(header, text="宿舍管理系统",
                 font=("Microsoft YaHei", 22, "bold"),
                 fg="#1E40AF", bg=BG).pack()
        tk.Label(header, text="Dormitory Management System",
                 font=("Microsoft YaHei", 10),
                 fg="#64748B", bg=BG).pack(anchor="w")

        # ===== 主卡片 =====
        card = tk.Frame(self.root, bg=SURFACE, highlightbackground="#CBD5E1",
                        highlightthickness=1, padx=SPACE_LG, pady=SPACE_MD)
        card.pack(fill="x", padx=SPACE_LG, pady=(0, SPACE_SM))

        # --- 数据库连接配置区 ---
        tk.Label(card, text="数据库连接配置",
                 font=("Microsoft YaHei", 12, "bold"),
                 fg="#1E40AF", bg=SURFACE).pack(anchor="w", pady=(0, SPACE_SM))

        fields = [
            ("服务器地址", "host", "localhost"),
            ("端口", "port", "3306"),
            ("数据库名", "database", "dormitory_system"),
            ("用户名", "user", "root"),
            ("密码", "password", ""),
        ]
        self.conn_entries = {}
        for label, key, default in fields:
            row = tk.Frame(card, bg=SURFACE)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=f"{label}:", width=10, anchor="e",
                     font=("Microsoft YaHei", 11), fg="#334155", bg=SURFACE).pack(
                side="left", padx=(0, SPACE_SM))
            show = "*" if key == "password" else ""
            entry = ttk.Entry(row, width=32, show=show)
            entry.insert(0, default)
            entry.pack(side="left")
            self.conn_entries[key] = entry

        # 连接操作按钮
        btn_row = tk.Frame(card, bg=SURFACE)
        btn_row.pack(fill="x", pady=(SPACE_MD, 0))
        ttk.Button(btn_row, text="测试连接", command=self._test_conn,
                   style="Small.TButton").pack(side="left", padx=(0, SPACE_SM))
        ttk.Button(btn_row, text="保存配置", command=self._save_config,
                   style="Small.TButton").pack(side="left")

        # --- 分隔线 ---
        sep = tk.Frame(card, bg="#E2E8F0", height=1)
        sep.pack(fill="x", pady=SPACE_MD)

        # --- 管理员登录区 ---
        tk.Label(card, text="管理员登录",
                 font=("Microsoft YaHei", 12, "bold"),
                 fg="#1E40AF", bg=SURFACE).pack(anchor="w", pady=(0, SPACE_SM))

        login_form = tk.Frame(card, bg=SURFACE)
        login_form.pack(fill="x")

        tk.Label(login_form, text="工号:", width=10, anchor="e",
                 font=("Microsoft YaHei", 11), fg="#334155", bg=SURFACE).grid(
            row=0, column=0, sticky="e", padx=(0, SPACE_SM), pady=3)
        self.admin_id_entry = ttk.Entry(login_form, width=28)
        self.admin_id_entry.grid(row=0, column=1, sticky="w", pady=3)

        tk.Label(login_form, text="密码:", width=10, anchor="e",
                 font=("Microsoft YaHei", 11), fg="#334155", bg=SURFACE).grid(
            row=1, column=0, sticky="e", padx=(0, SPACE_SM), pady=3)
        self.pwd_entry = ttk.Entry(login_form, width=28, show="*")
        self.pwd_entry.grid(row=1, column=1, sticky="w", pady=3)

        # 登录按钮
        ttk.Button(login_form, text="登  录", command=self._login,
                   style="Primary.TButton").grid(
            row=2, column=0, columnspan=2, pady=(SPACE_MD, 0))
        # 设置宽度
        login_form.grid_columnconfigure(1, minsize=200)

        # 绑定回车键
        self.root.bind("<Return>", lambda e: self._login())

        # ===== 底部状态栏 =====
        status_frame = tk.Frame(self.root, bg="#E2E8F0", height=28)
        status_frame.pack(fill="x", side="bottom")
        status_frame.pack_propagate(False)
        self.status_var = tk.StringVar(value="  就绪 — 请配置数据库连接并登录")
        tk.Label(status_frame, textvariable=self.status_var,
                 font=("Microsoft YaHei", 9), fg="#475569",
                 bg="#E2E8F0", anchor="w", padx=SPACE_SM).pack(fill="x")

        # 底部版权
        tk.Label(self.root, text="数据库系统实训 · 宿舍管理系统 · 2024",
                 font=("Microsoft YaHei", 8), fg="#94A3B8", bg=BG).pack(
            side="bottom", pady=(0, SPACE_SM))

    def _load_saved_config(self):
        config = load_config()
        for key, entry in self.conn_entries.items():
            val = config.get(key, "")
            entry.delete(0, "end")
            entry.insert(0, str(val))

    def _get_current_config(self):
        return {
            "host": self.conn_entries["host"].get().strip(),
            "port": int(self.conn_entries["port"].get().strip() or "3306"),
            "database": self.conn_entries["database"].get().strip(),
            "user": self.conn_entries["user"].get().strip(),
            "password": self.conn_entries["password"].get(),
        }

    def _test_conn(self):
        config = self._get_current_config()
        ok, msg = test_connection(config)
        self.status_var.set(f"  {msg}")
        if ok:
            messagebox.showinfo("连接成功", msg)
        else:
            messagebox.showerror("连接失败", msg)

    def _save_config(self):
        config = self._get_current_config()
        save_config(config)
        self.status_var.set("  配置已保存到 db_config.json")

    def _login(self):
        admin_id = self.admin_id_entry.get().strip()
        password = self.pwd_entry.get()

        if not admin_id or not password:
            messagebox.showwarning("提示", "请输入工号和密码！")
            return

        config = self._get_current_config()
        try:
            conn = get_connection(config)
            db = DBManager(conn)
            ok, result = db.verify_login(admin_id, password)
            if ok:
                self.status_var.set(f"  登录成功，欢迎 {result}")
                self.root.withdraw()
                from src.main_window import MainWindow
                main = MainWindow(conn, config, admin_id, result, on_logout=self._on_logout)
                main.run()
            else:
                messagebox.showerror("登录失败", result)
                self.status_var.set(f"  {result}")
        except Exception as e:
            detail = traceback.format_exc()
            print(detail)
            messagebox.showerror("登录异常", f"错误类型：{type(e).__name__}\n详细信息：{e}")
            self.status_var.set(f"  登录失败：{e}")

    def _on_logout(self):
        self.root.deiconify()
        self.admin_id_entry.delete(0, "end")
        self.pwd_entry.delete(0, "end")
        self.status_var.set("  已退出登录")

    def run(self):
        self.root.mainloop()
