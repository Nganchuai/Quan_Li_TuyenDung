"""Cấu hình ``ttk.Style`` dùng chung cho toàn ứng dụng."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import cau_hinh


def cau_hinh_kieu(root: tk.Misc) -> ttk.Style:
    """Áp dụng theme, font và màu thống nhất (Segoe UI, xanh #1F4E79)."""
    kieu = ttk.Style(root)
    try:
        kieu.theme_use("clam")
    except tk.TclError:  # pragma: no cover - phụ thuộc nền tảng
        pass

    root.configure(bg=cau_hinh.MAU_NEN)

    kieu.configure(".", font=cau_hinh.CHU_CO_BAN, background=cau_hinh.MAU_NEN)
    kieu.configure("TFrame", background=cau_hinh.MAU_NEN)
    kieu.configure("TLabel", background=cau_hinh.MAU_NEN)
    kieu.configure("TButton", padding=(8, 5), relief="flat", borderwidth=1,
                    background="#FFFFFF", bordercolor=cau_hinh.MAU_VIEN,
                    lightcolor="#FFFFFF", darkcolor="#FFFFFF")
    kieu.map("TButton", background=[("active", "#E8EEF9"), ("disabled", "#F1F5F9")],
              bordercolor=[("focus", cau_hinh.MAU_CHINH_NHAT)])
    kieu.configure("TNotebook", background=cau_hinh.MAU_NEN)
    kieu.configure("TNotebook.Tab", padding=(14, 6), font=cau_hinh.CHU_CO_BAN)
    kieu.map(
        "TNotebook.Tab",
        background=[("selected", cau_hinh.MAU_THE)],
        foreground=[("selected", cau_hinh.MAU_CHINH)],
    )

    kieu.configure("Accent.TButton", background=cau_hinh.MAU_CHINH_NHAT, foreground="white",
                    bordercolor=cau_hinh.MAU_CHINH_NHAT, lightcolor=cau_hinh.MAU_CHINH_NHAT,
                    darkcolor=cau_hinh.MAU_CHINH_NHAT, font=cau_hinh.CHU_DAM)
    kieu.map(
        "Accent.TButton",
        background=[("active", cau_hinh.MAU_CHINH), ("disabled", "#B0BEC5")],
        foreground=[("disabled", "#ECEFF1")],
    )
    kieu.configure("Danger.TButton", foreground=cau_hinh.MAU_NGUY_HIEM)
    kieu.configure("Success.TButton", foreground=cau_hinh.MAU_THANH_CONG)
    kieu.configure("Link.TButton", foreground=cau_hinh.MAU_CHINH_NHAT, padding=(2, 2))

    kieu.configure("Title.TLabel", font=cau_hinh.CHU_TIEU_DE, foreground=cau_hinh.MAU_CHINH)
    kieu.configure("Subtitle.TLabel", font=cau_hinh.CHU_TIEU_DE_PHU)
    kieu.configure("Section.TLabel", font=cau_hinh.CHU_DAM, foreground=cau_hinh.MAU_CHINH)
    kieu.configure("Error.TLabel", foreground=cau_hinh.MAU_NGUY_HIEM, font=cau_hinh.CHU_NHO)
    kieu.configure("Hint.TLabel", foreground=cau_hinh.MAU_NHAT, font=cau_hinh.CHU_NHO)
    kieu.configure("Success.TLabel", foreground=cau_hinh.MAU_THANH_CONG, font=cau_hinh.CHU_DAM)
    kieu.configure("Danger.TLabel", foreground=cau_hinh.MAU_NGUY_HIEM, font=cau_hinh.CHU_DAM)

    kieu.configure("Header.TFrame", background=cau_hinh.MAU_CHINH)
    kieu.configure(
        "Header.TLabel",
        background=cau_hinh.MAU_CHINH,
        foreground="white",
        font=cau_hinh.CHU_TIEU_DE_PHU,
    )
    kieu.configure("HeaderTitle.TLabel", background=cau_hinh.MAU_CHINH,
                    foreground="white", font=cau_hinh.CHU_TIEU_DE)

    kieu.configure("Status.TFrame", background="#E5E8EB")
    kieu.configure("Status.TLabel", background="#E5E8EB", font=cau_hinh.CHU_NHO)

    kieu.configure("Card.TFrame", background=cau_hinh.MAU_THE, relief="solid", borderwidth=1,
                    bordercolor=cau_hinh.MAU_VIEN)
    kieu.configure("Card.TLabel", background=cau_hinh.MAU_THE)
    kieu.configure("CardTitle.TLabel", background=cau_hinh.MAU_THE,
                    font=cau_hinh.CHU_DAM, foreground=cau_hinh.MAU_CHINH)

    kieu.configure("TLabelframe", background=cau_hinh.MAU_NEN, bordercolor=cau_hinh.MAU_VIEN)
    kieu.configure("TLabelframe.Label", background=cau_hinh.MAU_NEN,
                    font=cau_hinh.CHU_DAM, foreground=cau_hinh.MAU_CHINH)

    kieu.configure("Treeview", rowheight=cau_hinh.CHIEU_CAO_DONG, font=cau_hinh.CHU_CO_BAN,
                    background="#FFFFFF", fieldbackground="#FFFFFF", borderwidth=0)
    kieu.configure("Treeview.Heading", font=cau_hinh.CHU_DAM, background="#E8EEF9",
                    foreground=cau_hinh.MAU_CHINH, relief="flat", padding=(6, 5))
    kieu.map("Treeview.Heading", background=[("active", "#DCE6F7")])
    kieu.map("Treeview", background=[("selected", cau_hinh.MAU_CHINH_NHAT)],
              foreground=[("selected", "white")])

    kieu.configure("TEntry", padding=4, bordercolor=cau_hinh.MAU_VIEN,
                    lightcolor=cau_hinh.MAU_VIEN)
    kieu.map("TEntry", bordercolor=[("focus", cau_hinh.MAU_CHINH_NHAT)],
              lightcolor=[("focus", cau_hinh.MAU_CHINH_NHAT)])
    kieu.configure("TCombobox", padding=4, bordercolor=cau_hinh.MAU_VIEN)
    return kieu
