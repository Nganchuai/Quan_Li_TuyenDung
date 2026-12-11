"""Hàm tiện ích dùng chung cho giao diện."""

from __future__ import annotations

import os
import tkinter as tk
import webbrowser
from tkinter import messagebox

import cau_hinh
from utils.ngoai_le import (
    LoiNghiepVu,
    LoiTrungLap,
    LoiKhongTimThay,
    TuChoiQuyen,
    LoiTuyenDung,
    LoiLuuTru,
    LoiKiemTra,
)


def canh_giua_cua_so(cua_so: tk.Misc, width: int | None = None, height: int | None = None) -> None:
    cua_so.update_idletasks()
    win_width = width or cua_so.winfo_width()
    win_height = height or cua_so.winfo_height()
    x = max(0, (cua_so.winfo_screenwidth() - win_width) // 2)
    y = max(0, (cua_so.winfo_screenheight() - win_height) // 3)
    cua_so.geometry(f"{win_width}x{win_height}+{x}+{y}")


def huy_hen_gio_va_dong(cua_so: tk.Misc) -> None:
    """Hủy các lệnh ``after`` còn treo (customtkinter tạo sẵn) rồi mới đóng cửa sổ.

    Nếu không, Tcl sẽ in lỗi "invalid command name ..." ra console sau khi đóng.
    """
    try:
        for ma in cua_so.tk.call("after", "info"):
            # Gọi thẳng Tcl: after_cancel() còn xóa lệnh Tcl của widget,
            # khiến widget.destroy() sau đó lỗi "can't delete Tcl command".
            cua_so.tk.call("after", "cancel", ma)
    except tk.TclError:
        pass


def hien_loi(parent, exc, title: str = "Không thực hiện được") -> None:
    """Hiển thị thông báo lỗi cụ thể theo loại ngoại lệ."""
    if isinstance(exc, TuChoiQuyen):
        messagebox.showwarning("Không đủ quyền", str(exc), parent=parent)
    elif isinstance(exc, (LoiKiemTra, LoiTrungLap, LoiNghiepVu, LoiKhongTimThay)):
        messagebox.showwarning(title, str(exc), parent=parent)
    elif isinstance(exc, LoiLuuTru):
        messagebox.showerror("Lỗi dữ liệu", str(exc), parent=parent)
    elif isinstance(exc, LoiTuyenDung):
        messagebox.showwarning(title, str(exc), parent=parent)
    else:
        messagebox.showerror(
            "Lỗi không mong muốn",
            f"Đã xảy ra lỗi: {exc}\nChi tiết được ghi trong data/logs/activity.log.",
            parent=parent,
        )


def showwarning(parent, thong_bao: str, title: str = "Thông báo") -> None:
    messagebox.showwarning(title, thong_bao, parent=parent)


def mo_cv(parent, ngu_can, ung_vien) -> None:
    """Mở tệp CV của ứng viên bằng chương trình mặc định (PDF reader / Word)."""
    if ung_vien is None:
        showinfo(parent, "Hãy chọn một ứng viên trước.")
        return
    duong_dan = ngu_can.cac_ung_vien.duong_dan_tep_cv(ung_vien)
    if not duong_dan:
        showinfo(parent, f"Ứng viên “{ung_vien.ho_ten}” chưa nộp CV.", "Chưa có CV")
        return
    if not os.path.isfile(duong_dan):
        showwarning(parent, f"Không tìm thấy tệp CV:\n{duong_dan}", "Thiếu tệp CV")
        return
    if hasattr(os, "startfile"):
        os.startfile(duong_dan)  # type: ignore[attr-defined]
    else:
        webbrowser.open("file://" + os.path.abspath(duong_dan))


def showinfo(parent, thong_bao: str, title: str = "Thông báo") -> None:
    messagebox.showinfo(title, thong_bao, parent=parent)


def xac_nhan(parent, thong_bao: str, title: str = "Xác nhận") -> bool:
    return messagebox.askyesno(title, thong_bao, parent=parent)


def ho_so_nhan(ho_so, ung_vien, vi_tri) -> str:
    """Nhãn hiển thị trong Combobox: APP001 · Nguyễn Văn An · Python Developer."""
    name = ung_vien.ho_ten if ung_vien else ho_so.ung_vien_id
    title = vi_tri.title if vi_tri else ho_so.vi_tri_id
    return f"{ho_so.id} · {name} · {title}"


def mau_trang_thai(trang_thai: str) -> str:
    from hang_so import STAGE_COLORS

    return STAGE_COLORS.get(trang_thai, cau_hinh.MAU_NHAT)
