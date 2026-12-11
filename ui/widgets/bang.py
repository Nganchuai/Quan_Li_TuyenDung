"""Bảng dữ liệu dùng ``ttk.Treeview`` + sắp xếp theo tiêu đề cột."""

from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

import cau_hinh
from utils.kiem_tra_du_lieu import chuan_hoa_van_ban


class BangDuLieu(ttk.Frame):
    """Treeview kèm thanh cuộn dọc/ngang, cấu hình cột thống nhất."""

    def __init__(
        self,
        master,
        cac_cot: list[tuple[str, str, int]],
        height: int = 12,
        show: str = "headings",
        selectmode: str = "browse",
        cay_cot: bool = False,
    ) -> None:
        super().__init__(master)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        keys = ["#0"] if cay_cot else []
        keys += [khoa for khoa, _tieu_de, _width in cac_cot]
        self.cay = ttk.Treeview(
            self,
            columns=[khoa for khoa, _t, _w in cac_cot],
            show=show or "headings",
            height=height,
            selectmode=selectmode,
        )
        vertical = ttk.Scrollbar(self, orient="vertical", command=self.cay.yview)
        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.cay.xview)
        self.cay.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.cay.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        if cay_cot:
            self.cay.heading("#0", text="Giai đoạn / Ứng viên", anchor="w")
            self.cay.column("#0", width=240, minwidth=160, stretch=True)

        for khoa, title, width in cac_cot:
            self.cay.heading(khoa, text=title, anchor="w")
            self.cay.column(khoa, width=width, minwidth=60, anchor="w", stretch=True)

        self._configured_cac_cot = [khoa for khoa, _t, _w in cac_cot]
        self.tag_configure("even", background="#FFFFFF")
        self.tag_configure("odd", background="#F7F9FB")

    # ------------------------------------------------------------------
    @property
    def cac_cot(self) -> list[str]:
        return self._configured_cac_cot

    def clear(self) -> None:
        for muc in self.cay.get_children(""):
            self.cay.delete(muc)

    def insert(self, values: tuple | list, iid: str = "", tags: tuple = ()):
        return self.cay.insert("", "end", iid=iid or None, values=values, tags=tags)

    def iid_da_chon(self) -> str | None:
        lua_chon = self.cay.selection()
        return lua_chon[0] if lua_chon else None

    def cac_id_da_chon(self) -> list[str]:
        return list(self.cay.selection())

    def tag_configure(self, name: str, **cac_tuy_chon) -> None:
        self.cay.tag_configure(name, **cac_tuy_chon)

    def gan_chon(self, callback) -> None:
        self.cay.bind("<<TreeviewSelect>>", callback)

    def gan_click_doi(self, callback) -> None:
        self.cay.bind("<Double-1>", callback)


# ----------------------------------------------------------------------
def tao_sap_xep(
    cay: ttk.Treeview,
    so_cac_cot: tuple[str, ...] = (),
    ngay_cac_cot: tuple[str, ...] = (),
) -> None:
    """Click tiêu đề cột để sắp xếp tăng/giảm (F07)."""
    state = {"column": None, "descending": False}

    def sap_xep_theo(column: str) -> None:
        if state["column"] == column:
            state["descending"] = not state["descending"]
        else:
            state["column"] = column
            state["descending"] = False

        def khoa(muc_id: str):
            raw = cay.set(muc_id, column)
            if column in so_cac_cot:
                digits = re.sub(r"[^\d.-]", "", raw.replace(".", ""))
                try:
                    return float(digits or 0)
                except ValueError:
                    return 0.0
            if column in ngay_cac_cot:
                parts = raw.split("/")
                if len(parts) == 3:
                    try:
                        return (int(parts[2]), int(parts[1]), int(parts[0]))
                    except ValueError:
                        pass
                return (0, 0, 0)
            return chuan_hoa_van_ban(raw)

        children = sorted(cay.get_children(""), key=khoa, reverse=state["descending"])
        for index, muc_id in enumerate(children):
            cay.move(muc_id, "", index)

        for khac in cay["columns"]:
            text = cay.heading(khac, "text").replace(" ▲", "").replace(" ▼", "")
            cay.heading(khac, text=text)
        mui_ten = " ▼" if state["descending"] else " ▲"
        cay.heading(column, text=cay.heading(column, "text") + mui_ten)

    for column in cay["columns"]:
        cay.heading(
            column,
            command=lambda col=column: sap_xep_theo(col),
        )


def gan_cuon_chuot(widget: tk.Misc, canvas: tk.Canvas) -> None:
    """Cuộn bằng con lăn trên vùng Canvas (dùng cho chế độ xem thẻ)."""
    def on_wheel(su_kien) -> None:
        delta = -1 if su_kien.delta > 0 else 1
        canvas.yview_scroll(delta * 2, "units")

    widget.bind("<Enter>", lambda _e: widget.bind_all("<MouseWheel>", on_wheel))
    widget.bind("<Leave>", lambda _e: widget.unbind_all("<MouseWheel>"))
    canvas.configure(bg=cau_hinh.MAU_NEN)
