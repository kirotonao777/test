"""主界面模块"""
import tkinter as tk
from tkinter import ttk, messagebox

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from src.db_manager import DBManager
from src.repair_manager import RepairManager
from src.styles import (
    apply_theme, BG, SURFACE, TEXT, TEXT_SECONDARY,
    PRIMARY, PRIMARY_LIGHT, PRIMARY_DARK, DANGER, SUCCESS,
    SPACE_XS, SPACE_SM, SPACE_MD, SPACE_LG, SPACE_XL,
    FONT_FAMILY, FONT_BASE, FONT_SM,
    apply_tree_stripes, add_required,
)

matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
matplotlib.rcParams["axes.unicode_minus"] = False


class MainWindow:
    """主界面：5个选项卡管理宿舍系统数据"""

    def __init__(self, connection, config, admin_id, admin_name, on_logout=None):
        self.db = DBManager(connection, config)
        self.repair_mgr = RepairManager()
        self.conn = connection
        self.admin_id = admin_id
        self.admin_name = admin_name
        self.on_logout = on_logout

        self.top = tk.Toplevel()
        self.top.title(f"宿舍管理系统 — {admin_name}")
        self.top.geometry("1024x680")
        self.top.minsize(900, 600)
        self.top.configure(bg=BG)
        self.top.protocol("WM_DELETE_WINDOW", self._on_close)
        apply_theme(self.top)
        self._center_window()

        self._build_ui()
        self._refresh_all()

    def _center_window(self):
        self.top.update_idletasks()
        w, h = 1024, 680
        sw = self.top.winfo_screenwidth()
        sh = self.top.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.top.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # ===== 顶部导航栏 =====
        navbar = tk.Frame(self.top, bg=SURFACE, height=48,
                          highlightbackground="#E2E8F0", highlightthickness=1)
        navbar.pack(fill="x")
        navbar.pack_propagate(False)

        # 品牌
        tk.Label(navbar, text="宿舍管理系统",
                 font=(FONT_FAMILY, 14, "bold"), fg=PRIMARY,
                 bg=SURFACE).pack(side="left", padx=SPACE_LG, pady=SPACE_SM)

        # 右侧用户信息
        user_frame = tk.Frame(navbar, bg=SURFACE)
        user_frame.pack(side="right", padx=SPACE_LG)

        tk.Label(user_frame, text=f"{self.admin_name}",
                 font=(FONT_FAMILY, FONT_BASE, "bold"),
                 fg=TEXT, bg=SURFACE).pack(side="left")
        tk.Label(user_frame, text=f"（{self.admin_id}）",
                 font=(FONT_FAMILY, FONT_SM),
                 fg=TEXT_SECONDARY, bg=SURFACE).pack(side="left", padx=(2, SPACE_MD))

        logout_btn = tk.Button(user_frame, text="退出登录",
                               font=(FONT_FAMILY, FONT_SM),
                               fg="#64748B", bg=SURFACE, bd=1,
                               relief="solid", cursor="hand2",
                               activebackground="#F1F5F9",
                               command=self._logout)
        logout_btn.pack(side="left")

        # ===== 选项卡 =====
        self.notebook = ttk.Notebook(self.top, padding=(SPACE_SM, SPACE_SM))
        self.notebook.pack(fill="both", expand=True)

        self._build_dashboard_tab()
        self._build_building_tab()
        self._build_room_tab()
        self._build_student_tab()
        self._build_query_tab()
        self._build_admin_tab()
        self._build_repair_tab()

        # ===== 底部状态栏 =====
        status_frame = tk.Frame(self.top, bg="#E2E8F0", height=24)
        status_frame.pack(fill="x", side="bottom")
        status_frame.pack_propagate(False)
        self.status_var = tk.StringVar(value="  就绪")
        tk.Label(status_frame, textvariable=self.status_var,
                 font=(FONT_FAMILY, 8), fg="#64748B", bg="#E2E8F0",
                 anchor="w", padx=SPACE_SM).pack(fill="x")

    # ==================== Tab 1: 宿舍楼管理 ====================

    def _build_building_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  宿舍楼管理  ")

        header = tk.Frame(frame, bg=BG)
        header.pack(fill="x", padx=SPACE_SM, pady=(SPACE_SM, 0))
        tk.Label(header, text="宿舍楼信息管理",
                 font=(FONT_FAMILY, 13, "bold"), fg=TEXT, bg=BG).pack(side="left")
        tk.Label(header, text="管理各公寓楼的基本信息与分配",
                 font=(FONT_FAMILY, FONT_SM), fg=TEXT_SECONDARY, bg=BG).pack(
            side="left", padx=SPACE_MD)

        cols = ("楼号", "楼名", "层数", "管理员工号", "管理员姓名")
        self.building_tree = self._make_tree(frame, cols, (70, 160, 60, 100, 110))
        self._bind_right_click(self.building_tree, "building")
        self._add_crud_buttons(frame, "building", self.building_tree)

    # ==================== Tab 2: 房间管理 ====================

    def _build_room_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  房间管理  ")

        header = tk.Frame(frame, bg=BG)
        header.pack(fill="x", padx=SPACE_SM, pady=(SPACE_SM, 0))
        tk.Label(header, text="房间信息管理",
                 font=(FONT_FAMILY, 13, "bold"), fg=TEXT, bg=BG).pack(side="left")

        # 筛选栏
        filter_bar = tk.Frame(frame, bg=SURFACE, highlightbackground="#E2E8F0",
                              highlightthickness=1)
        filter_bar.pack(fill="x", padx=SPACE_SM, pady=(SPACE_SM, 0))

        tk.Label(filter_bar, text="  筛选条件：", font=(FONT_FAMILY, FONT_SM),
                 fg=TEXT_SECONDARY, bg=SURFACE).pack(side="left", padx=(SPACE_SM, 2))
        tk.Label(filter_bar, text="楼号", font=(FONT_FAMILY, FONT_SM),
                 fg=TEXT_SECONDARY, bg=SURFACE).pack(side="left")
        self.room_filter_var = tk.StringVar()
        self.room_filter_combo = ttk.Combobox(
            filter_bar, textvariable=self.room_filter_var, width=10, state="readonly")
        self.room_filter_combo.pack(side="left", padx=SPACE_SM)
        self.room_filter_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_rooms())
        ttk.Button(filter_bar, text="显示全部",
                   command=lambda: (self.room_filter_var.set(""), self._refresh_rooms()),
                   style="Small.TButton").pack(side="left", padx=SPACE_SM)
        ttk.Button(filter_bar, text="刷新筛选列表", command=self._refresh_building_combos,
                   style="Small.TButton").pack(side="left")

        cols = ("房间编号", "房间号", "容量", "录入日期", "楼号")
        self.room_tree = self._make_tree(frame, cols, (80, 90, 60, 100, 60))
        self._bind_right_click(self.room_tree, "room")
        self._add_crud_buttons(frame, "room", self.room_tree)

    # ==================== Tab 3: 学生管理 ====================

    def _build_student_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  学生管理  ")

        header = tk.Frame(frame, bg=BG)
        header.pack(fill="x", padx=SPACE_SM, pady=(SPACE_SM, 0))
        tk.Label(header, text="学生入住管理",
                 font=(FONT_FAMILY, 13, "bold"), fg=TEXT, bg=BG).pack(side="left")

        filter_bar = tk.Frame(frame, bg=SURFACE, highlightbackground="#E2E8F0",
                              highlightthickness=1)
        filter_bar.pack(fill="x", padx=SPACE_SM, pady=(SPACE_SM, 0))

        tk.Label(filter_bar, text="  筛选条件：", font=(FONT_FAMILY, FONT_SM),
                 fg=TEXT_SECONDARY, bg=SURFACE).pack(side="left", padx=(SPACE_SM, 2))
        tk.Label(filter_bar, text="房间编号", font=(FONT_FAMILY, FONT_SM),
                 fg=TEXT_SECONDARY, bg=SURFACE).pack(side="left")
        self.stu_filter_var = tk.StringVar()
        self.stu_filter_combo = ttk.Combobox(
            filter_bar, textvariable=self.stu_filter_var, width=10, state="readonly")
        self.stu_filter_combo.pack(side="left", padx=SPACE_SM)
        self.stu_filter_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_students())
        ttk.Button(filter_bar, text="显示全部",
                   command=lambda: (self.stu_filter_var.set(""), self._refresh_students()),
                   style="Small.TButton").pack(side="left", padx=SPACE_SM)

        cols = ("学号", "姓名", "性别", "专业", "电话", "入住日期", "房间编号")
        self.student_tree = self._make_tree(frame, cols, (100, 80, 40, 130, 110, 95, 70))
        self._bind_right_click(self.student_tree, "student")

        # 按钮栏：智能推荐 + CRUD
        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill="x", padx=SPACE_SM, pady=(0, SPACE_SM))

        ttk.Button(bar, text="智能推荐", command=self._on_smart_recommend,
                   style="Primary.TButton").pack(side="left", padx=(0, SPACE_MD))

        ttk.Button(bar, text="添加", command=lambda: self._on_add("student"),
                   style="Primary.TButton").pack(side="left", padx=(0, SPACE_SM))
        ttk.Button(bar, text="修改", command=lambda: self._on_edit("student", self.student_tree),
                   style="TButton").pack(side="left", padx=(0, SPACE_SM))
        del_btn = tk.Button(bar, text="删除",
                            font=(FONT_FAMILY, FONT_BASE),
                            fg="white", bg=DANGER,
                            activebackground="#B91C1C", activeforeground="white",
                            relief="flat", padx=SPACE_LG, pady=2, cursor="hand2",
                            command=lambda: self._on_delete("student", self.student_tree))
        del_btn.pack(side="left", padx=(0, SPACE_MD))
        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=SPACE_SM)
        ttk.Button(bar, text="刷新", command=lambda: self._refresh_tree("student"),
                   style="Small.TButton").pack(side="left", padx=(SPACE_SM, 0))

    # ==================== Tab 4: 信息查询 ====================

    def _build_query_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  信息查询  ")

        paned = ttk.PanedWindow(frame, orient="vertical")
        paned.pack(fill="both", expand=True, padx=SPACE_SM, pady=SPACE_SM)

        # 上半部分：学生搜索
        top = ttk.LabelFrame(paned, text="学生信息搜索", padding=SPACE_MD)
        paned.add(top, weight=1)

        search_bar = tk.Frame(top, bg=BG)
        search_bar.pack(fill="x", pady=(0, SPACE_SM))
        tk.Label(search_bar, text="输入学号或姓名:",
                 font=(FONT_FAMILY, FONT_BASE), fg=TEXT, bg=BG).pack(side="left")
        self.search_entry = ttk.Entry(search_bar, width=22)
        self.search_entry.pack(side="left", padx=SPACE_SM)
        ttk.Button(search_bar, text="搜索", command=self._search_students,
                   style="Primary.TButton").pack(side="left")
        self.search_entry.bind("<Return>", lambda e: self._search_students())

        cols1 = ("学号", "姓名", "性别", "专业", "电话", "入住日期", "房间号", "楼栋")
        self.search_tree = self._make_tree(top, cols1, (100, 80, 40, 100, 100, 90, 70, 130))

        # 下半部分
        bottom = ttk.Frame(paned)
        paned.add(bottom, weight=1)

        # 房间状态视图（左侧）
        left = ttk.LabelFrame(bottom, text="房间状态总览", padding=SPACE_MD)
        left.pack(side="left", fill="both", expand=True, padx=(0, SPACE_SM))
        cols2 = ("房间编号", "所属楼栋", "房间号", "容纳人数", "实住人数", "空位数")
        self.status_tree = self._make_tree(left, cols2, (70, 110, 70, 70, 70, 70))
        btn_bar = tk.Frame(left, bg=BG)
        btn_bar.pack(fill="x", pady=(SPACE_SM, 0))
        ttk.Button(btn_bar, text="刷新状态", command=self._refresh_room_status,
                   style="Small.TButton").pack()

        # 楼栋统计（右侧）
        right = ttk.LabelFrame(bottom, text="楼栋统计", padding=SPACE_MD)
        right.pack(side="right", fill="both", expand=True)

        stat_bar = tk.Frame(right, bg=BG)
        stat_bar.pack(fill="x", pady=(0, SPACE_SM))
        tk.Label(stat_bar, text="选择楼栋:",
                 font=(FONT_FAMILY, FONT_BASE), fg=TEXT, bg=BG).pack(side="left")
        self.stat_building_var = tk.StringVar()
        self.stat_combo = ttk.Combobox(
            stat_bar, textvariable=self.stat_building_var, width=10, state="readonly")
        self.stat_combo.pack(side="left", padx=SPACE_SM)
        ttk.Button(stat_bar, text="查询统计", command=self._building_stat,
                   style="Primary.TButton").pack(side="left", padx=(SPACE_SM, 0))

        cols3 = ("楼号", "楼名", "层数", "房间数", "应住人数", "实住人数", "空位数")
        self.stat_tree = self._make_tree(right, cols3, (50, 110, 50, 60, 70, 70, 60))

    # ==================== Tab 5: 管理员管理 ====================

    def _build_admin_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  管理员管理  ")

        header = tk.Frame(frame, bg=BG)
        header.pack(fill="x", padx=SPACE_SM, pady=(SPACE_SM, 0))
        tk.Label(header, text="系统管理员管理",
                 font=(FONT_FAMILY, 13, "bold"), fg=TEXT, bg=BG).pack(side="left")
        tk.Label(header, text="管理可登录系统的管理员账号",
                 font=(FONT_FAMILY, FONT_SM), fg=TEXT_SECONDARY, bg=BG).pack(
            side="left", padx=SPACE_MD)

        cols = ("工号", "姓名", "联系电话")
        self.admin_tree = self._make_tree(frame, cols, (120, 140, 180))
        self._bind_right_click(self.admin_tree, "admin")
        self._add_crud_buttons(frame, "admin", self.admin_tree)

    # ==================== Treeview 工具 ====================

    def _make_tree(self, parent, columns, widths):
        container = tk.Frame(parent, bg=SURFACE, highlightbackground="#E2E8F0",
                             highlightthickness=1)
        container.pack(fill="both", expand=True, padx=SPACE_SM, pady=SPACE_SM)

        tree = ttk.Treeview(container, columns=columns, show="headings",
                            selectmode="browse")
        for col, w in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center", minwidth=40)

        vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        return tree

    def _add_crud_buttons(self, parent, table_type, tree):
        bar = tk.Frame(parent, bg=BG)
        bar.pack(fill="x", padx=SPACE_SM, pady=(0, SPACE_SM))

        ttk.Button(bar, text="添加", command=lambda: self._on_add(table_type),
                   style="Primary.TButton").pack(side="left", padx=(0, SPACE_SM))
        ttk.Button(bar, text="修改", command=lambda: self._on_edit(table_type, tree),
                   style="TButton").pack(side="left", padx=(0, SPACE_SM))
        # 删除按钮用红色
        del_btn = tk.Button(bar, text="删除",
                            font=(FONT_FAMILY, FONT_BASE),
                            fg="white", bg=DANGER,
                            activebackground="#B91C1C", activeforeground="white",
                            relief="flat", padx=SPACE_LG, pady=2, cursor="hand2",
                            command=lambda: self._on_delete(table_type, tree))
        del_btn.pack(side="left", padx=(0, SPACE_MD))

        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=SPACE_SM)
        ttk.Button(bar, text="刷新", command=lambda: self._refresh_tree(table_type),
                   style="Small.TButton").pack(side="left", padx=(SPACE_SM, 0))

    def _bind_right_click(self, tree, table_type):
        tree.bind("<Button-3>", lambda e: (
            tree.selection_set(tree.identify_row(e.y)),
            self._on_tree_right_click(e, table_type, tree)
        ))

    def _on_tree_right_click(self, event, table_type, tree):
        selected = tree.selection()
        if not selected:
            return

        menu = tk.Menu(self.top, tearoff=0)

        if table_type == "repair":
            menu.add_command(label="查看详情",
                             command=lambda: self._on_view_detail(table_type, tree))
            menu.add_command(label="修改",
                             command=lambda: self._on_repair_edit())
            menu.add_separator()
            menu.add_command(label="删除",
                             command=lambda: self._on_repair_delete())
        else:
            menu.add_command(label="查看详情",
                             command=lambda: self._on_view_detail(table_type, tree))
            menu.add_command(label="修改",
                             command=lambda: self._on_edit(table_type, tree))
            menu.add_separator()
            menu.add_command(label="删除",
                             command=lambda: self._on_delete(table_type, tree))

        menu.post(event.x_root, event.y_root)

    def _on_view_detail(self, table_type, tree):
        selected = tree.selection()
        if not selected:
            return
        values = tree.item(selected[0], "values")
        cols = [tree.heading(c, "text") for c in tree["columns"]]

        lines = []
        for col, val in zip(cols, values):
            lines.append(f"  {col}：{val}")

        detail = "\n".join(lines)

        detail_dlg = tk.Toplevel(self.top)
        detail_dlg.title("查看详情")
        detail_dlg.geometry("380x300")
        detail_dlg.resizable(False, False)
        detail_dlg.configure(bg=SURFACE)
        detail_dlg.transient(self.top)
        detail_dlg.grab_set()

        title_bar = tk.Frame(detail_dlg, bg=PRIMARY, height=40)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)
        type_names = {"building": "宿舍楼", "room": "房间", "student": "学生",
                      "admin": "管理员", "repair": "报修记录"}
        tk.Label(title_bar, text=f"{type_names.get(table_type, '')} 详细信息",
                 font=(FONT_FAMILY, 13, "bold"), fg="white",
                 bg=PRIMARY).pack(side="left", padx=SPACE_LG, pady=SPACE_SM)

        text_frame = tk.Frame(detail_dlg, bg=SURFACE, padx=SPACE_XL, pady=SPACE_LG)
        text_frame.pack(fill="both", expand=True)
        tk.Label(text_frame, text=detail, font=(FONT_FAMILY, FONT_BASE),
                 fg=TEXT, bg=SURFACE, justify="left").pack(anchor="w")

        tk.Button(detail_dlg, text="关闭", command=detail_dlg.destroy,
                  font=(FONT_FAMILY, FONT_BASE), bg=SURFACE,
                  relief="solid", cursor="hand2", padx=SPACE_XL).pack(pady=(0, SPACE_LG))

        # center
        detail_dlg.update_idletasks()
        pw, ph = self.top.winfo_width(), self.top.winfo_height()
        px, py = self.top.winfo_x(), self.top.winfo_y()
        dw, dh = detail_dlg.winfo_width(), detail_dlg.winfo_height()
        detail_dlg.geometry(f"+{px + (pw - dw) // 2}+{py + (ph - dh) // 2}")

    # ==================== 数据刷新 ====================

    def _refresh_all(self):
        self._refresh_buildings()
        self._refresh_rooms()
        self._refresh_students()
        self._refresh_admins()
        self._refresh_room_status()
        self._refresh_building_combos()
        self._refresh_repairs()
        self._refresh_dashboard()

    def _refresh_tree(self, table_type):
        mapping = {
            "building": self._refresh_buildings,
            "room": self._refresh_rooms,
            "student": self._refresh_students,
            "admin": self._refresh_admins,
        }
        mapping.get(table_type, lambda: None)()
        self.status_var.set(f"  {table_type} 列表已刷新")

    def _clear_tree(self, tree):
        for item in tree.get_children():
            tree.delete(item)

    def _refresh_buildings(self):
        self._clear_tree(self.building_tree)
        rows = self.building_tree.get_children()
        for row in self.db.get_buildings():
            self.building_tree.insert("", "end", values=(
                row["building_id"], row["building_name"], row["floors"],
                row.get("admin_id", ""), row.get("admin_name", "")))
        apply_tree_stripes(self.building_tree, self.building_tree.get_children())

    def _refresh_rooms(self):
        self._clear_tree(self.room_tree)
        bid = self.room_filter_var.get()
        for row in self.db.get_rooms(building_id=bid if bid else None):
            self.room_tree.insert("", "end", values=(
                row["room_id"], row["room_no"], row["capacity"],
                str(row["create_date"]) if row["create_date"] else "",
                row["building_id"]))
        apply_tree_stripes(self.room_tree, self.room_tree.get_children())

    def _refresh_students(self):
        self._clear_tree(self.student_tree)
        rid = self.stu_filter_var.get()
        for row in self.db.get_students(room_id=int(rid) if rid else None):
            self.student_tree.insert("", "end", values=(
                row["stu_id"], row["stu_name"], row.get("gender", ""),
                row.get("major", ""), row.get("phone", ""),
                str(row["checkin_date"]) if row["checkin_date"] else "",
                row.get("room_id", "")))
        apply_tree_stripes(self.student_tree, self.student_tree.get_children())

    def _refresh_admins(self):
        self._clear_tree(self.admin_tree)
        for row in self.db.get_admins():
            self.admin_tree.insert("", "end", values=(
                row["admin_id"], row["admin_name"], row.get("phone", "")))
        apply_tree_stripes(self.admin_tree, self.admin_tree.get_children())

    def _refresh_room_status(self):
        self._clear_tree(self.status_tree)
        for row in self.db.get_room_status():
            self.status_tree.insert("", "end", values=(
                row["房间编号"], row["所属楼栋"], row["房间号"],
                row["容纳人数"], row["实住人数"], row["空位数"]))
        apply_tree_stripes(self.status_tree, self.status_tree.get_children())

    def _refresh_building_combos(self):
        buildings = self.db.get_buildings()
        bids = [b["building_id"] for b in buildings]
        self.room_filter_combo["values"] = [""] + bids
        self.stat_combo["values"] = bids
        rooms = self.db.get_rooms()
        rids = [str(r["room_id"]) for r in rooms]
        self.stu_filter_combo["values"] = [""] + rids

    # ==================== 搜索与统计 ====================

    def _search_students(self):
        keyword = self.search_entry.get().strip()
        if not keyword:
            messagebox.showwarning("提示", "请输入搜索关键词！")
            return
        self._clear_tree(self.search_tree)
        for row in self.db.search_students(keyword):
            self.search_tree.insert("", "end", values=(
                row["stu_id"], row["stu_name"], row.get("gender", ""),
                row.get("major", ""), row.get("phone", ""),
                str(row["checkin_date"]) if row["checkin_date"] else "",
                row.get("room_no", ""), row.get("building_name", "")))
        apply_tree_stripes(self.search_tree, self.search_tree.get_children())
        count = len(self.search_tree.get_children())
        self.status_var.set(f"  搜索完成：找到 {count} 条匹配记录")

    def _building_stat(self):
        bid = self.stat_building_var.get()
        if not bid:
            messagebox.showwarning("提示", "请先选择楼栋！")
            return
        self._clear_tree(self.stat_tree)
        for row in self.db.get_building_stat(bid):
            self.stat_tree.insert("", "end", values=(
                row["楼号"], row["楼名"], row["层数"],
                row["房间数"], row["应住人数"], row["实住人数"], row["空位数"]))
        apply_tree_stripes(self.stat_tree, self.stat_tree.get_children())

    # ==================== Tab 0: 首页仪表盘 ====================

    def _build_dashboard_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  首页概览  ")

        canvas = tk.Canvas(frame, bg=BG, highlightthickness=0)
        vsb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)

        self.dash_inner = tk.Frame(canvas, bg=BG)
        self.dash_inner.bind("<Configure>",
                             lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.dash_inner, anchor="nw")
        canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # 统计卡片行
        cards_frame = tk.Frame(self.dash_inner, bg=BG)
        cards_frame.pack(fill="x", padx=SPACE_XL, pady=(SPACE_LG, SPACE_SM))

        card_colors = [PRIMARY, SUCCESS, "#D97706", DANGER]
        card_icons = ["楼栋总数", "房间总数", "入住学生", "待处理报修"]
        self.dash_card_frames = []
        self.dash_card_values = []

        for i, (color, icon) in enumerate(zip(card_colors, card_icons)):
            card = tk.Frame(cards_frame, bg=SURFACE, highlightbackground="#E2E8F0",
                            highlightthickness=1, width=200, height=100)
            card.pack(side="left", fill="both", expand=True, padx=(0 if i == 0 else SPACE_SM, 0))
            card.pack_propagate(False)

            accent = tk.Frame(card, bg=color, width=4)
            accent.pack(side="left", fill="y")

            inner = tk.Frame(card, bg=SURFACE)
            inner.pack(side="left", fill="both", expand=True, padx=SPACE_MD, pady=SPACE_MD)

            val_label = tk.Label(inner, text="—", font=(FONT_FAMILY, 28, "bold"),
                                 fg=color, bg=SURFACE)
            val_label.pack(anchor="w")

            tk.Label(inner, text=icon, font=(FONT_FAMILY, FONT_SM),
                     fg=TEXT_SECONDARY, bg=SURFACE).pack(anchor="w")

            self.dash_card_values.append(val_label)
            self.dash_card_frames.append(card)

        # 图表行
        charts_frame = tk.Frame(self.dash_inner, bg=BG)
        charts_frame.pack(fill="both", expand=True, padx=SPACE_XL, pady=(0, SPACE_SM))

        chart_left = tk.Frame(charts_frame, bg=SURFACE, highlightbackground="#E2E8F0",
                              highlightthickness=1)
        chart_left.pack(side="left", fill="both", expand=True,
                        padx=(0, SPACE_SM // 2))

        chart_right = tk.Frame(charts_frame, bg=SURFACE, highlightbackground="#E2E8F0",
                               highlightthickness=1)
        chart_right.pack(side="right", fill="both", expand=True,
                         padx=(SPACE_SM // 2, 0))

        self.dash_chart_left = chart_left
        self.dash_chart_right = chart_right

        # 刷新按钮
        btn_bar = tk.Frame(self.dash_inner, bg=BG)
        btn_bar.pack(fill="x", padx=SPACE_XL, pady=(SPACE_SM, SPACE_LG))
        ttk.Button(btn_bar, text="刷新仪表盘", command=self._refresh_dashboard,
                   style="Primary.TButton").pack(side="left")

    def _refresh_dashboard(self):
        try:
            stats = self.db.get_dashboard_stats()
        except Exception:
            return

        bld_cnt = stats["building_count"]
        room_cnt = stats["room_count"]
        total_cap = stats["total_capacity"]
        stu_cnt = stats["student_count"]
        repair_pending = len([r for r in self.repair_mgr.get_all()
                              if r["status"] == "待处理"])
        occ_rate = f"{stu_cnt / total_cap * 100:.1f}%" if total_cap > 0 else "—"

        values = [
            f"{bld_cnt} 栋",
            f"{room_cnt} 间",
            f"{stu_cnt} 人",
            f"{repair_pending} 条",
        ]
        for label, val in zip(self.dash_card_values, values):
            label.config(text=val)

        building_stats = stats["building_stats"]
        gender_dist = stats["gender_dist"]

        # 左侧图表：楼栋入住率
        for w in self.dash_chart_left.winfo_children():
            w.destroy()
        fig1 = Figure(figsize=(3.8, 2.8), dpi=100, facecolor=SURFACE)
        ax1 = fig1.add_subplot(111)
        if building_stats:
            names = [bs["building_name"] for bs in building_stats]
            caps = [float(bs["capacity"]) for bs in building_stats]
            occs = [float(bs["occupied"]) for bs in building_stats]
            x = range(len(names))
            w = 0.35
            bars1 = ax1.bar([i - w / 2 for i in x], caps, w, label="应住人数",
                            color="#93C5FD", edgecolor=PRIMARY, linewidth=0.5)
            bars2 = ax1.bar([i + w / 2 for i in x], occs, w, label="实住人数",
                            color=PRIMARY, edgecolor=PRIMARY_DARK, linewidth=0.5)
            ax1.set_xticks(x)
            ax1.set_xticklabels(names, fontsize=8)
            ax1.legend(fontsize=8, loc="upper right")
            ax1.set_ylabel("人数", fontsize=9)
            ax1.set_title("各楼栋入住统计", fontsize=11, fontweight="bold", color=TEXT)
            ax1.tick_params(axis="y", labelsize=8)
            ax1.set_ylim(0, max(caps) * 1.3 if caps else 10)
            for bar in bars1:
                ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                         str(int(bar.get_height())), ha="center", fontsize=7, color="#64748B")
            for bar in bars2:
                ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                         str(int(bar.get_height())), ha="center", fontsize=7, color=PRIMARY)
        fig1.tight_layout(pad=2)
        canvas1 = FigureCanvasTkAgg(fig1, self.dash_chart_left)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill="both", expand=True, padx=SPACE_SM, pady=SPACE_SM)

        # 右侧图表：性别比例
        for w in self.dash_chart_right.winfo_children():
            w.destroy()
        fig2 = Figure(figsize=(3.8, 2.8), dpi=100, facecolor=SURFACE)
        ax2 = fig2.add_subplot(111)
        if gender_dist:
            labels = [g["gender"] for g in gender_dist]
            sizes = [g["cnt"] for g in gender_dist]
            colors = ["#3B82F6", "#F472B6", "#94A3B8"]
            wedges, texts, autotexts = ax2.pie(
                sizes, labels=labels, autopct="%1.1f%%",
                colors=colors[:len(labels)],
                textprops={"fontsize": 9}
            )
            for at in autotexts:
                at.set_fontweight("bold")
        ax2.set_title("学生性别分布", fontsize=11, fontweight="bold", color=TEXT)
        canvas2 = FigureCanvasTkAgg(fig2, self.dash_chart_right)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill="both", expand=True, padx=SPACE_SM, pady=SPACE_SM)

    # ==================== Tab 6: 报修管理 ====================

    def _build_repair_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="  报修管理  ")

        header = tk.Frame(frame, bg=BG)
        header.pack(fill="x", padx=SPACE_SM, pady=(SPACE_SM, 0))
        tk.Label(header, text="报修记录管理",
                 font=(FONT_FAMILY, 13, "bold"), fg=TEXT, bg=BG).pack(side="left")
        tk.Label(header, text="登记与跟踪宿舍设施维修情况",
                 font=(FONT_FAMILY, FONT_SM), fg=TEXT_SECONDARY, bg=BG).pack(
            side="left", padx=SPACE_MD)

        filter_bar = tk.Frame(frame, bg=SURFACE, highlightbackground="#E2E8F0",
                              highlightthickness=1)
        filter_bar.pack(fill="x", padx=SPACE_SM, pady=(SPACE_SM, 0))

        tk.Label(filter_bar, text="  筛选状态：", font=(FONT_FAMILY, FONT_SM),
                 fg=TEXT_SECONDARY, bg=SURFACE).pack(side="left", padx=(SPACE_SM, 2))
        self.repair_filter_var = tk.StringVar(value="全部")
        repair_combo = ttk.Combobox(
            filter_bar, textvariable=self.repair_filter_var,
            values=["全部", "待处理", "维修中", "已完成"],
            width=10, state="readonly")
        repair_combo.pack(side="left", padx=SPACE_SM)
        repair_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_repairs())

        cols = ("报修编号", "房间号", "所属楼栋", "问题描述", "状态", "报修日期", "完成日期")
        self.repair_tree = self._make_tree(frame, cols, (70, 80, 110, 200, 70, 95, 95))
        self._bind_right_click(self.repair_tree, "repair")

        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill="x", padx=SPACE_SM, pady=(0, SPACE_SM))

        ttk.Button(bar, text="新增报修", command=self._on_repair_add,
                   style="Primary.TButton").pack(side="left", padx=(0, SPACE_SM))
        ttk.Button(bar, text="修改", command=self._on_repair_edit,
                   style="TButton").pack(side="left", padx=(0, SPACE_SM))
        del_btn = tk.Button(bar, text="删除",
                            font=(FONT_FAMILY, FONT_BASE),
                            fg="white", bg=DANGER,
                            activebackground="#B91C1C", activeforeground="white",
                            relief="flat", padx=SPACE_LG, pady=2, cursor="hand2",
                            command=self._on_repair_delete)
        del_btn.pack(side="left", padx=(0, SPACE_MD))

        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=SPACE_SM)

        ttk.Button(bar, text="标记完成", command=lambda: self._on_repair_status("已完成"),
                   style="Small.TButton").pack(side="left", padx=(SPACE_SM, SPACE_SM))
        ttk.Button(bar, text="开始维修", command=lambda: self._on_repair_status("维修中"),
                   style="Small.TButton").pack(side="left")

        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=SPACE_SM)
        ttk.Button(bar, text="刷新", command=self._refresh_repairs,
                   style="Small.TButton").pack(side="left", padx=(SPACE_SM, 0))

    def _refresh_repairs(self):
        self._clear_tree(self.repair_tree)
        status_filter = self.repair_filter_var.get()
        records = self.repair_mgr.get_all()
        if status_filter != "全部":
            records = [r for r in records if r["status"] == status_filter]
        for r in records:
            self.repair_tree.insert("", "end", values=(
                r["repair_id"], r["room_no"], r["building_name"],
                r["description"], r["status"],
                r["report_date"], r.get("finish_date", "") or ""))
        apply_tree_stripes(self.repair_tree, self.repair_tree.get_children())

    def _on_repair_add(self):
        dialog = RepairDialog(self.top, self.db, title="新增报修")
        if dialog.result:
            self.repair_mgr.add(
                dialog.result["room_id"],
                dialog.result["room_no"],
                dialog.result["building_name"],
                dialog.result["description"]
            )
            self._refresh_repairs()
            self._refresh_dashboard()
            self.status_var.set("  报修记录添加成功")

    def _on_repair_edit(self):
        selected = self.repair_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条报修记录！")
            return
        values = self.repair_tree.item(selected[0], "values")
        data = {
            "repair_id": int(values[0]), "room_no": values[1],
            "building_name": values[2], "description": values[3],
            "status": values[4], "report_date": values[5],
            "finish_date": values[6] if len(values) > 6 else "",
        }
        dialog = RepairDialog(self.top, self.db, data=data, title="修改报修")
        if dialog.result:
            self.repair_mgr.update(
                data["repair_id"],
                description=dialog.result["description"],
                status=dialog.result["status"]
            )
            self._refresh_repairs()
            self._refresh_dashboard()
            self.status_var.set("  报修记录修改成功")

    def _on_repair_delete(self):
        selected = self.repair_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条报修记录！")
            return
        values = self.repair_tree.item(selected[0], "values")
        rid = int(values[0])
        if not messagebox.askyesno("确认删除",
                                   f"确定要删除报修记录 #{rid} 吗？\n\n此操作不可撤销！"):
            return
        self.repair_mgr.delete(rid)
        self._refresh_repairs()
        self._refresh_dashboard()
        self.status_var.set("  报修记录删除成功")

    def _on_repair_status(self, new_status):
        selected = self.repair_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条报修记录！")
            return
        values = self.repair_tree.item(selected[0], "values")
        rid = int(values[0])
        update_data = {"status": new_status}
        if new_status == "已完成":
            from datetime import date
            update_data["finish_date"] = str(date.today())
        else:
            update_data["finish_date"] = None
        self.repair_mgr.update(rid, **update_data)
        self._refresh_repairs()
        self._refresh_dashboard()
        self.status_var.set(f"  报修 #{rid} 状态已更新为「{new_status}」")

    # ==================== 智能推荐 ====================

    def _on_smart_recommend(self):
        """打开智能推荐对话框，选择房间后自动打开学生添加表单"""
        dialog = RecommendRoomDialog(self.top, self.db, title="智能推荐房间")
        if dialog.result:
            self._on_add("student", prefill=dialog.result)

    # ==================== CRUD 操作 ====================

    def _on_add(self, table_type, prefill=None):
        dialog = FormDialog(self.top, table_type, self.db, title="添加", prefill=prefill)
        if dialog.result:
            self._refresh_tree(table_type)
            self._refresh_building_combos()
            self.status_var.set(f"  {table_type} 添加成功")

    def _on_edit(self, table_type, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条记录！")
            return
        values = tree.item(selected[0], "values")
        if table_type == "building" and len(values) >= 5:
            data = {"building_id": values[0], "building_name": values[1],
                    "floors": int(values[2]), "admin_id": values[3]}
        elif table_type == "room" and len(values) >= 5:
            data = {"room_id": int(values[0]), "room_no": values[1],
                    "capacity": int(values[2]), "building_id": values[4]}
        elif table_type == "student" and len(values) >= 7:
            data = {"stu_id": values[0], "stu_name": values[1],
                    "gender": values[2], "major": values[3],
                    "phone": values[4], "room_id": values[6]}
        elif table_type == "admin" and len(values) >= 3:
            data = {"admin_id": values[0], "admin_name": values[1],
                    "phone": values[2]}
        else:
            return
        dialog = FormDialog(self.top, table_type, self.db, data=data, title="修改")
        if dialog.result:
            self._refresh_tree(table_type)
            self._refresh_building_combos()
            self.status_var.set(f"  {table_type} 修改成功")

    def _on_delete(self, table_type, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条记录！")
            return
        values = tree.item(selected[0], "values")
        pk = values[0]
        if not messagebox.askyesno("⚠ 确认删除",
                                   f"确定要删除这条记录吗？\n\n主键: {pk}\n\n此操作不可撤销！"):
            return
        try:
            if table_type == "building":
                self.db.delete_building(pk)
            elif table_type == "room":
                self.db.delete_room(int(pk))
                self.repair_mgr.delete_by_room(int(pk))
            elif table_type == "student":
                self.db.delete_student(pk)
            elif table_type == "admin":
                self.db.delete_admin(pk)
            self._refresh_tree(table_type)
            self._refresh_building_combos()
            self.status_var.set(f"  {table_type} 删除成功")
            messagebox.showinfo("提示", "删除成功！")
        except Exception as e:
            messagebox.showerror("删除失败", str(e))

    # ==================== 辅助 ====================

    def _logout(self):
        if messagebox.askyesno("退出确认", "确定要退出当前登录吗？"):
            self.top.destroy()
            if self.on_logout:
                self.on_logout()

    def _on_close(self):
        self.conn.close()
        self.top.destroy()
        if self.on_logout:
            self.on_logout()

    def run(self):
        self.top.mainloop()


# ==================== 通用表单对话框 ====================

class FormDialog:
    """通用增/改表单弹窗（带必填标记）"""

    FIELDS = {
        "building": [
            ("building_id", "楼号", str, True),
            ("building_name", "楼名", str, True),
            ("floors", "层数", int, True),
            ("admin_id", "管理员工号", str, False),
        ],
        "room": [
            ("room_no", "房间号", str, True),
            ("capacity", "容纳人数", int, True),
            ("building_id", "所属楼号", str, True),
        ],
        "student": [
            ("stu_id", "学号", str, True),
            ("stu_name", "姓名", str, True),
            ("gender", "性别", str, False),
            ("major", "专业", str, False),
            ("phone", "电话", str, False),
            ("room_id", "房间编号", int, True),
        ],
        "admin": [
            ("admin_id", "工号", str, True),
            ("admin_name", "姓名", str, True),
            ("phone", "电话", str, False),
        ],
    }

    def __init__(self, parent, table_type, db_manager, data=None, title="编辑", prefill=None):
        self.db = db_manager
        self.table_type = table_type
        self.edit_mode = data is not None
        self.orig_data = data or {}
        self.prefill = prefill or {}
        self.result = None
        self.entries = {}

        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"{title} — {self._type_name()}")
        h = 280 + len(self.FIELDS[self.table_type]) * 35
        self.dialog.geometry(f"420x{h}")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=SURFACE)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self._build_form()
        self._center(parent)
        self.dialog.wait_window()

    def _type_name(self):
        names = {"building": "宿舍楼", "room": "房间", "student": "学生", "admin": "管理员"}
        return names.get(self.table_type, "")

    def _build_form(self):
        fields = self.FIELDS[self.table_type]

        # 标题栏
        title_bar = tk.Frame(self.dialog, bg=PRIMARY, height=44)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)
        mode = "修改" if self.edit_mode else "新增"
        tk.Label(title_bar, text=f"{mode}{self._type_name()}",
                 font=(FONT_FAMILY, 14, "bold"), fg="white",
                 bg=PRIMARY).pack(side="left", padx=SPACE_LG, pady=SPACE_SM)

        # 表单区域
        form = tk.Frame(self.dialog, bg=SURFACE, padx=SPACE_XL, pady=SPACE_LG)
        form.pack(fill="both", expand=True)

        for i, (key, label, caster, required) in enumerate(fields):
            # 标签（必填字段加 * 号）
            label_text = f"{label}:" if not required else f"{label} *:"
            lbl = tk.Label(form, text=label_text, width=12, anchor="e",
                           font=(FONT_FAMILY, FONT_BASE),
                           fg=TEXT if not required else DANGER,
                           bg=SURFACE)
            lbl.grid(row=i, column=0, sticky="e", padx=(0, SPACE_SM), pady=5)

            entry = ttk.Entry(form, width=28)
            if key in self.orig_data:
                entry.insert(0, str(self.orig_data[key] if self.orig_data[key] is not None else ""))
                if key in ("building_id", "stu_id"):
                    entry.configure(state="readonly")
            elif key in self.prefill:
                entry.insert(0, str(self.prefill[key] if self.prefill[key] is not None else ""))
            entry.grid(row=i, column=1, sticky="w", pady=5)
            self.entries[key] = entry

        # 必填提示
        tk.Label(form, text="* 为必填项", font=(FONT_FAMILY, 8),
                 fg=TEXT_SECONDARY, bg=SURFACE).grid(
            row=len(fields), column=0, columnspan=2, sticky="w", pady=(SPACE_SM, 0))

        # 按钮栏
        btn_bar = tk.Frame(self.dialog, bg=SURFACE)
        btn_bar.pack(pady=(0, SPACE_LG))
        ttk.Button(btn_bar, text="确定", command=self._submit,
                   style="Primary.TButton").pack(side="left", padx=SPACE_SM)
        ttk.Button(btn_bar, text="取消", command=self.dialog.destroy,
                   style="TButton").pack(side="left", padx=SPACE_SM)

    def _center(self, parent):
        self.dialog.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_x(), parent.winfo_y()
        dw = self.dialog.winfo_width()
        dh = self.dialog.winfo_height()
        x = px + (pw - dw) // 2
        y = py + (ph - dh) // 2
        self.dialog.geometry(f"+{x}+{y}")

    def _submit(self):
        try:
            data = {}
            for key, entry in self.entries.items():
                val = entry.get().strip()
                if val == "" and entry.cget("state") == "readonly":
                    val = self.orig_data.get(key, "")
                field_info = {f[0]: f for f in self.FIELDS[self.table_type]}
                caster = field_info[key][2]
                if caster == int and val == "":
                    val = None
                elif caster == int:
                    val = int(val)
                elif val == "":
                    val = None
                data[key] = val

            if self.edit_mode:
                self._do_update(data)
            else:
                self._do_insert(data)

            self.result = data
            self.dialog.destroy()
        except ValueError as e:
            messagebox.showwarning("输入错误", f"请输入正确的数值：{e}")
        except Exception as e:
            messagebox.showerror("操作失败", str(e))

    def _do_insert(self, data):
        t = self.table_type
        if t == "building":
            self.db.add_building(data["building_id"], data["building_name"],
                                 data["floors"], data.get("admin_id"))
        elif t == "room":
            self.db.add_room(data["room_no"], data["capacity"], data["building_id"])
        elif t == "student":
            self.db.add_student(data["stu_id"], data["stu_name"], data.get("gender"),
                                data.get("major"), data.get("phone"), data["room_id"])
        elif t == "admin":
            self.db.add_admin(data["admin_id"], data["admin_name"], data.get("phone"))

    def _do_update(self, data):
        t = self.table_type
        if t == "building":
            self.db.update_building(data["building_id"], data["building_name"],
                                    data["floors"], data.get("admin_id"))
        elif t == "room":
            self.db.update_room(self.orig_data["room_id"], data["room_no"],
                                data["capacity"], data["building_id"])
        elif t == "student":
            self.db.update_student(data["stu_id"], data["stu_name"], data.get("gender"),
                                   data.get("major"), data.get("phone"), data.get("room_id"))
        elif t == "admin":
            self.db.update_admin(self.orig_data["admin_id"], data["admin_id"],
                                data["admin_name"], data.get("phone"))


# ==================== 报修表单对话框 ====================

class RepairDialog:
    """报修专用表单弹窗（新增/修改），支持房间选择"""

    def __init__(self, parent, db_manager, data=None, title="新增报修"):
        self.db = db_manager
        self.edit_mode = data is not None
        self.orig_data = data or {}
        self.result = None

        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"{title}")
        self.dialog.geometry("450x320" if self.edit_mode else "450x300")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=SURFACE)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self._build_form()
        self._center(parent)
        self.dialog.wait_window()

    def _build_form(self):
        mode = "修改" if self.edit_mode else "新增"
        title_bar = tk.Frame(self.dialog, bg=PRIMARY, height=44)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)
        tk.Label(title_bar, text=f"{mode}报修记录",
                 font=(FONT_FAMILY, 14, "bold"), fg="white",
                 bg=PRIMARY).pack(side="left", padx=SPACE_LG, pady=SPACE_SM)

        form = tk.Frame(self.dialog, bg=SURFACE, padx=SPACE_XL, pady=SPACE_LG)
        form.pack(fill="both", expand=True)

        # 加载房间选项
        rooms = self.db.get_rooms()
        self.room_options = {}
        room_list = []
        for r in rooms:
            bld_name = ""
            buildings = self.db.get_buildings()
            for b in buildings:
                if b["building_id"] == r["building_id"]:
                    bld_name = b["building_name"]
                    break
            label = f"{r['room_no']} ({bld_name})"
            self.room_options[label] = {
                "room_id": r["room_id"], "room_no": r["room_no"],
                "building_name": bld_name
            }
            room_list.append(label)

        # 房间选择
        tk.Label(form, text="房间 *:", width=12, anchor="e",
                 font=(FONT_FAMILY, FONT_BASE), fg=DANGER, bg=SURFACE).grid(
            row=0, column=0, sticky="e", padx=(0, SPACE_SM), pady=5)

        if self.edit_mode:
            room_text = f"{self.orig_data['room_no']} ({self.orig_data['building_name']})"
            self.room_var = tk.StringVar(value=room_text)
            room_combo = ttk.Combobox(form, textvariable=self.room_var,
                                       values=[room_text], state="readonly", width=26)
        else:
            self.room_var = tk.StringVar()
            room_combo = ttk.Combobox(form, textvariable=self.room_var,
                                       values=room_list, state="readonly", width=26)
            if room_list:
                self.room_var.set(room_list[0])
        room_combo.grid(row=0, column=1, sticky="w", pady=5)

        # 问题描述
        tk.Label(form, text="问题描述 *:", width=12, anchor="e",
                 font=(FONT_FAMILY, FONT_BASE), fg=DANGER, bg=SURFACE).grid(
            row=1, column=0, sticky="e", padx=(0, SPACE_SM), pady=5)
        self.desc_entry = ttk.Entry(form, width=28)
        if self.edit_mode:
            self.desc_entry.insert(0, self.orig_data.get("description", ""))
        self.desc_entry.grid(row=1, column=1, sticky="w", pady=5)

        # 状态（仅编辑模式）
        if self.edit_mode:
            tk.Label(form, text="处理状态:", width=12, anchor="e",
                     font=(FONT_FAMILY, FONT_BASE), fg=TEXT, bg=SURFACE).grid(
                row=2, column=0, sticky="e", padx=(0, SPACE_SM), pady=5)
            self.status_var = tk.StringVar(value=self.orig_data.get("status", "待处理"))
            status_combo = ttk.Combobox(
                form, textvariable=self.status_var,
                values=["待处理", "维修中", "已完成"],
                state="readonly", width=26)
            status_combo.grid(row=2, column=1, sticky="w", pady=5)

        # 提示
        tk.Label(form, text="* 为必填项", font=(FONT_FAMILY, 8),
                 fg=TEXT_SECONDARY, bg=SURFACE).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(SPACE_SM, 0))

        # 按钮
        btn_bar = tk.Frame(self.dialog, bg=SURFACE)
        btn_bar.pack(pady=(0, SPACE_LG))
        ttk.Button(btn_bar, text="确定", command=self._submit,
                   style="Primary.TButton").pack(side="left", padx=SPACE_SM)
        ttk.Button(btn_bar, text="取消", command=self.dialog.destroy,
                   style="TButton").pack(side="left", padx=SPACE_SM)

    def _submit(self):
        room_label = self.room_var.get()
        description = self.desc_entry.get().strip()

        if not room_label:
            messagebox.showwarning("提示", "请选择房间！")
            return
        if not description:
            messagebox.showwarning("提示", "请输入问题描述！")
            return

        if self.edit_mode:
            self.result = {
                "description": description,
                "status": self.status_var.get()
            }
        else:
            room_info = self.room_options.get(room_label, {})
            self.result = {
                "room_id": room_info.get("room_id"),
                "room_no": room_info.get("room_no", ""),
                "building_name": room_info.get("building_name", ""),
                "description": description
            }
        self.dialog.destroy()

    def _center(self, parent):
        self.dialog.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_x(), parent.winfo_y()
        dw = self.dialog.winfo_width()
        dh = self.dialog.winfo_height()
        x = px + (pw - dw) // 2
        y = py + (ph - dh) // 2
        self.dialog.geometry(f"+{x}+{y}")


# ==================== 智能推荐房间对话框 ====================

class RecommendRoomDialog:
    """智能推荐房间：按同性别优先 + 空位多优先排序"""

    def __init__(self, parent, db_manager, title="智能推荐房间"):
        self.db = db_manager
        self.result = None

        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("550x460")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=SURFACE)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self._build_form()
        self._center(parent)
        self.dialog.wait_window()

    def _build_form(self):
        title_bar = tk.Frame(self.dialog, bg=PRIMARY, height=44)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)
        tk.Label(title_bar, text="智能推荐房间（同性别优先 · 空位多优先）",
                 font=(FONT_FAMILY, 13, "bold"), fg="white",
                 bg=PRIMARY).pack(side="left", padx=SPACE_LG, pady=SPACE_SM)

        filter_bar = tk.Frame(self.dialog, bg=SURFACE)
        filter_bar.pack(fill="x", padx=SPACE_LG, pady=(SPACE_MD, 0))
        tk.Label(filter_bar, text="学生性别：",
                 font=(FONT_FAMILY, FONT_BASE), fg=TEXT, bg=SURFACE).pack(side="left")
        self.gender_var = tk.StringVar(value="")
        gender_combo = ttk.Combobox(filter_bar, textvariable=self.gender_var,
                                     values=["", "男", "女"], state="readonly", width=6)
        gender_combo.pack(side="left", padx=SPACE_SM)
        gender_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh())
        ttk.Button(filter_bar, text="查询", command=self._refresh,
                   style="Small.TButton").pack(side="left", padx=SPACE_SM)

        tk.Label(filter_bar, text="提示：选择性别后自动推荐最合适的房间",
                 font=(FONT_FAMILY, 8), fg=TEXT_SECONDARY, bg=SURFACE).pack(
            side="right")

        cols = ("房间编号", "房间号", "所属楼栋", "容量", "已住", "空位", "同性别")
        tree_frame = tk.Frame(self.dialog, bg=SURFACE)
        tree_frame.pack(fill="both", expand=True, padx=SPACE_LG, pady=SPACE_MD)

        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings",
                                  selectmode="browse")
        widths = (70, 70, 110, 50, 50, 50, 60)
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center", minwidth=40)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        btn_bar = tk.Frame(self.dialog, bg=SURFACE)
        btn_bar.pack(pady=(0, SPACE_LG))
        ttk.Button(btn_bar, text="选择此房间并添加学生",
                   command=self._confirm, style="Primary.TButton").pack(
            side="left", padx=SPACE_SM)
        ttk.Button(btn_bar, text="取消", command=self.dialog.destroy,
                   style="TButton").pack(side="left", padx=SPACE_SM)

        self._refresh()

    def _refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        gender = self.gender_var.get()
        gender = gender if gender else None
        rooms = self.db.get_available_rooms(gender)

        for r in rooms:
            same = "是" if r.get("same_gender") == 1 else "—"
            self.tree.insert("", "end", values=(
                r["room_id"], r["room_no"], r["building_name"],
                r["capacity"], r["occupied"], r["available"], same))
        apply_tree_stripes(self.tree, self.tree.get_children())

    def _confirm(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一个房间！")
            return
        values = self.tree.item(selected[0], "values")
        self.result = {"room_id": values[0], "gender": self.gender_var.get() or ""}
        self.dialog.destroy()

    def _center(self, parent):
        self.dialog.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_x(), parent.winfo_y()
        dw = self.dialog.winfo_width()
        dh = self.dialog.winfo_height()
        x = px + (pw - dw) // 2
        y = py + (ph - dh) // 2
        self.dialog.geometry(f"+{x}+{y}")
