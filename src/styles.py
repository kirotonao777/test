"""ttk 全局主题系统 — 专业蓝色系"""
import tkinter as tk
from tkinter import ttk


# ==================== 设计令牌 ====================

# 主色调
PRIMARY      = "#1E40AF"   # blue-800
PRIMARY_LIGHT = "#3B82F6"  # blue-500
PRIMARY_DARK  = "#1E3A5F"  # 深蓝

# 中性色
BG           = "#F1F5F9"   # slate-100 页面背景
SURFACE      = "#FFFFFF"   # white 卡片/表格背景
TEXT          = "#0F172A"   # slate-900 主文字
TEXT_SECONDARY = "#475569" # slate-600 次要文字
BORDER       = "#CBD5E1"   # slate-300 边框
DIVIDER      = "#E2E8F0"   # slate-200 分割线

# 语义色
SUCCESS      = "#16A34A"   # green-600
DANGER        = "#DC2626"   # red-600
DANGER_HOVER  = "#B91C1C"   # red-700
WARNING       = "#D97706"   # amber-600

# 字号
FONT_FAMILY  = "Microsoft YaHei"
FONT_SM      = 10
FONT_BASE    = 11
FONT_LG      = 13
FONT_XL      = 18

# 间距（像素）
SPACE_XS  = 4
SPACE_SM  = 8
SPACE_MD  = 12
SPACE_LG  = 16
SPACE_XL  = 24


def apply_theme(root=None):
    """应用全局 ttk 主题"""
    style = ttk.Style()

    # 尝试使用可定制性最强的主题
    available = style.theme_names()
    if "clam" in available:
        style.theme_use("clam")
    elif "alt" in available:
        style.theme_use("alt")

    _configure_frames(style)
    _configure_labels(style)
    _configure_buttons(style)
    _configure_entries(style)
    _configure_treeview(style)
    _configure_notebook(style)
    _configure_labelframe(style)
    _configure_separator(style)
    _configure_combobox(style)

    if root:
        root.configure(bg=BG)

    return style


def _configure_frames(style):
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=SURFACE, relief="solid", borderwidth=1)
    style.configure("Toolbar.TFrame", background=SURFACE)

def _configure_labels(style):
    style.configure("TLabel", background=BG, foreground=TEXT,
                    font=(FONT_FAMILY, FONT_BASE))
    style.configure("Title.TLabel", font=(FONT_FAMILY, FONT_XL, "bold"),
                    foreground=PRIMARY, background=SURFACE)
    style.configure("Subtitle.TLabel", font=(FONT_FAMILY, FONT_LG, "bold"),
                    foreground=TEXT)
    style.configure("Muted.TLabel", foreground=TEXT_SECONDARY,
                    font=(FONT_FAMILY, FONT_SM))
    style.configure("Danger.TLabel", foreground=DANGER)
    style.configure("Success.TLabel", foreground=SUCCESS)
    # 表格内的标签
    style.configure("Table.TLabel", background=SURFACE, foreground=TEXT)

def _configure_buttons(style):
    # 主按钮
    style.configure("TButton",
                    font=(FONT_FAMILY, FONT_BASE),
                    padding=(SPACE_LG, SPACE_SM),
                    borderwidth=1,
                    relief="raised")
    style.map("TButton",
              background=[("active", PRIMARY_LIGHT), ("!active", SURFACE)],
              foreground=[("active", "white"), ("!active", TEXT)])

    # 主要操作按钮（登录、保存等）
    style.configure("Primary.TButton",
                    background=PRIMARY,
                    foreground="white",
                    font=(FONT_FAMILY, FONT_BASE, "bold"),
                    padding=(SPACE_XL, SPACE_SM),
                    borderwidth=0)
    style.map("Primary.TButton",
              background=[("active", PRIMARY_DARK), ("disabled", BORDER)],
              foreground=[("active", "white"), ("disabled", TEXT_SECONDARY)])

    # 危险操作按钮（删除等）
    style.configure("Danger.TButton",
                    background=DANGER,
                    foreground="white",
                    font=(FONT_FAMILY, FONT_BASE),
                    padding=(SPACE_LG, SPACE_SM),
                    borderwidth=0)
    style.map("Danger.TButton",
              background=[("active", DANGER_HOVER)],
              foreground=[("active", "white")])

    # 小按钮（工具栏用）
    style.configure("Small.TButton",
                    font=(FONT_FAMILY, FONT_SM),
                    padding=(SPACE_MD, 2))

def _configure_entries(style):
    style.configure("TEntry",
                    fieldbackground=SURFACE,
                    foreground=TEXT,
                    borderwidth=1,
                    padding=(SPACE_SM, SPACE_SM))

def _configure_treeview(style):
    style.configure("Treeview",
                    background=SURFACE,
                    foreground=TEXT,
                    fieldbackground=SURFACE,
                    rowheight=32,
                    font=(FONT_FAMILY, FONT_BASE),
                    borderwidth=1)
    style.configure("Treeview.Heading",
                    background="#E2E8F0",
                    foreground=TEXT,
                    font=(FONT_FAMILY, FONT_BASE, "bold"),
                    relief="flat",
                    padding=(SPACE_SM, SPACE_SM))
    style.map("Treeview",
              background=[("selected", PRIMARY_LIGHT)],
              foreground=[("selected", "white")])
    style.map("Treeview.Heading",
              background=[("active", "#CBD5E1")])

    # Treeview 行条纹（用 tag 实现，此处只做基本配置）
    style.configure("stripe.Treeview", background="#F8FAFC")
    style.configure("stripe.Treeview", foreground=TEXT)

def _configure_notebook(style):
    style.configure("TNotebook",
                    background=BG,
                    borderwidth=0,
                    tabmargins=[2, 5, 2, 0])
    style.configure("TNotebook.Tab",
                    font=(FONT_FAMILY, FONT_BASE),
                    padding=(SPACE_LG, SPACE_SM),
                    borderwidth=0)
    style.map("TNotebook.Tab",
              background=[("selected", SURFACE), ("!selected", BG)],
              foreground=[("selected", PRIMARY), ("!selected", TEXT_SECONDARY)],
              expand=[("selected", [1, 1, 1, 0])])

def _configure_labelframe(style):
    style.configure("TLabelframe",
                    background=BG,
                    borderwidth=1,
                    relief="solid",
                    bordercolor=BORDER)
    style.configure("TLabelframe.Label",
                    background=BG,
                    foreground=PRIMARY,
                    font=(FONT_FAMILY, FONT_BASE, "bold"))

def _configure_separator(style):
    style.configure("TSeparator", background=DIVIDER)

def _configure_combobox(style):
    style.configure("TCombobox",
                    background=SURFACE,
                    foreground=TEXT,
                    arrowcolor=TEXT,
                    padding=(SPACE_SM, SPACE_SM))
    style.map("TCombobox",
              fieldbackground=[("readonly", SURFACE)],
              foreground=[("readonly", TEXT)])


# ==================== Treeview 行条纹辅助 ====================

def apply_tree_stripes(tree, rows):
    """给 Treeview 行添加交替背景色"""
    for i, item in enumerate(rows):
        tag = "even" if i % 2 == 0 else "odd"
        tree.item(item, tags=(tag,))
    tree.tag_configure("even", background=SURFACE)
    tree.tag_configure("odd", background="#F8FAFC")


def add_required(label_text):
    """将标签文字加上红色 * 号"""
    return f"{label_text} *"
