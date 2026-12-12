"""Các widget nhập liệu có nhãn và dòng báo lỗi (``LabeledEntry``, ...)."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import ttk

import cau_hinh
from utils.kiem_tra_du_lieu import doc_ngay

try:  # tkcalendar là tùy chọn – có fallback nếu chưa cài
    from tkcalendar import DateEntry

    CO_TKCALENDAR = True
except Exception:  # pragma: no cover - môi trường không có tkcalendar
    DateEntry = None  # type: ignore
    CO_TKCALENDAR = False


class _CoSoCoNhan(ttk.Frame):
    """Khung nhãn + widget + dòng lỗi."""

    def __init__(self, master, label: str, bat_buoc: bool = False, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self.columnconfigure(0, weight=1)
        text = f"{label} *" if bat_buoc else label
        self._nhan = ttk.Label(self, text=text)
        self._nhan.grid(row=0, column=0, sticky="w")
        self._loi = ttk.Label(self, text="", style="Error.TLabel", wraplength=260)
        self._loi.grid(row=2, column=0, sticky="w")
        self._loi.grid_remove()

    def hien_loi(self, thong_bao: str) -> None:
        self._loi.configure(text=thong_bao)
        self._loi.grid()

    def dat_nhan(self, text: str) -> None:
        self._nhan.configure(text=text)

    def xoa_loi(self) -> None:
        self._loi.configure(text="")
        self._loi.grid_remove()


class ONhapCoNhan(_CoSoCoNhan):
    """``ttk.Entry`` kèm nhãn và dòng báo lỗi."""

    def __init__(
        self,
        master,
        label: str,
        width: int = 28,
        bat_buoc: bool = False,
        show: str | None = None,
        **kwargs,
    ) -> None:
        super().__init__(master, label, bat_buoc, **kwargs)
        self.bien = tk.StringVar()
        self.o_nhap = ttk.Entry(
            self, textvariable=self.bien, width=width, show=show or ""
        )
        self.o_nhap.grid(row=1, column=0, sticky="ew", pady=(2, 0))

    def get(self) -> str:
        return self.bien.get().strip()

    def set(self, gia_tri) -> None:
        self.bien.set("" if gia_tri is None else str(gia_tri))
        self.xoa_loi()

    def focus(self) -> None:
        self.o_nhap.focus_set()

    @property
    def widget(self) -> ttk.Entry:
        return self.o_nhap


class HopChonCoNhan(_CoSoCoNhan):
    """``ttk.Combobox`` kèm nhãn."""

    def __init__(
        self,
        master,
        label: str,
        values: list[str] | tuple[str, ...] = (),
        width: int = 26,
        bat_buoc: bool = False,
        chi_doc: bool = True,
        **kwargs,
    ) -> None:
        super().__init__(master, label, bat_buoc, **kwargs)
        self.bien = tk.StringVar()
        self.combo = ttk.Combobox(
            self,
            textvariable=self.bien,
            values=list(values),
            width=width,
            state="readonly" if chi_doc else "normal",
        )
        self.combo.grid(row=1, column=0, sticky="ew", pady=(2, 0))

    def get(self) -> str:
        return self.bien.get().strip()

    def set(self, gia_tri) -> None:
        self.bien.set("" if gia_tri is None else str(gia_tri))
        self.xoa_loi()

    def dat_cac_gia_tri(self, values: list[str] | tuple[str, ...]) -> None:
        self.combo.configure(values=list(values))

    @property
    def widget(self) -> ttk.Combobox:
        return self.combo


class OSoCoNhan(_CoSoCoNhan):
    """``ttk.Spinbox`` kèm nhãn."""

    def __init__(
        self,
        master,
        label: str,
        from_: int = 0,
        to: int = 100,
        increment: int = 1,
        width: int = 10,
        bat_buoc: bool = False,
        **kwargs,
    ) -> None:
        super().__init__(master, label, bat_buoc, **kwargs)
        self.bien = tk.StringVar(value=str(from_))
        self.spin = ttk.Spinbox(
            self,
            from_=from_,
            to=to,
            increment=increment,
            textvariable=self.bien,
            width=width,
        )
        self.spin.grid(row=1, column=0, sticky="w", pady=(2, 0))

    def get(self) -> str:
        return self.bien.get().strip()

    def set(self, gia_tri) -> None:
        self.bien.set("" if gia_tri is None else str(gia_tri))
        self.xoa_loi()


class ONgayCoNhan(_CoSoCoNhan):
    """Chọn ngày bằng ``tkcalendar.DateEntry``; tự fallback sang Entry + regex."""

    def __init__(
        self,
        master,
        label: str,
        bat_buoc: bool = False,
        cho_phep_rong: bool = True,
        width: int = 14,
        **kwargs,
    ) -> None:
        super().__init__(master, label, bat_buoc, **kwargs)
        self.cho_phep_rong = cho_phep_rong
        self.bien = tk.StringVar()
        if CO_TKCALENDAR:
            self.o_nhap = DateEntry(
                self,
                width=width,
                date_pattern="dd/mm/yyyy",
                background=cau_hinh.MAU_CHINH_NHAT,
                foreground="white",
                headersbackground="#E8EEF9",
                selectbackground=cau_hinh.MAU_CHINH_NHAT,
                borderwidth=2,
            )
            self.o_nhap.grid(row=1, column=0, sticky="w", pady=(2, 0))
            if cho_phep_rong:
                self.o_nhap.delete(0, "end")
        else:  # fallback: nhập tay dd/mm/yyyy
            self.o_nhap = ttk.Entry(self, textvariable=self.bien, width=width)
            self.o_nhap.grid(row=1, column=0, sticky="w", pady=(2, 0))
            ttk.Label(self, text="dd/mm/yyyy", style="Hint.TLabel").grid(
                row=1, column=0, sticky="e", padx=(0, 4)
            )

    # ------------------------------------------------------------------
    def get(self) -> str:
        if CO_TKCALENDAR:
            return str(self.o_nhap.get()).strip()
        return self.bien.get().strip()

    def lay_ngay(self) -> date | None:
        """Trả về ``date`` hoặc ``None`` nếu để trống; ném lỗi nếu nhập sai."""
        if CO_TKCALENDAR:
            try:
                gia_tri = self.o_nhap.get_date()
            except (ValueError, TypeError):
                text = self.get()
                if not text:
                    return None
                return doc_ngay(text, "Ngày", bat_buoc=False)
            return gia_tri
        return doc_ngay(self.get(), "Ngày", bat_buoc=False)

    def dat_ngay(self, gia_tri: date | None) -> None:
        self.xoa_loi()
        if CO_TKCALENDAR:
            if gia_tri is None:
                self.o_nhap.delete(0, "end")
            else:
                self.o_nhap.set_date(gia_tri)
        else:
            self.bien.set(gia_tri.strftime("%d/%m/%Y") if gia_tri else "")

    @property
    def widget(self):
        return self.o_nhap


def tao_van_ban_cuon(
    master,
    height: int = 4,
    width: int = 40,
    chi_doc: bool = False,
) -> tuple[ttk.Frame, tk.Text]:
    """Tạo ``Text`` có thanh cuộn dọc, trả về ``(khung, widget)``."""
    khung = ttk.Frame(master)
    khung.columnconfigure(0, weight=1)
    khung.rowconfigure(0, weight=1)
    text = tk.Text(
        khung,
        height=height,
        width=width,
        wrap="word",
        font=cau_hinh.CHU_CO_BAN,
        relief="solid",
        borderwidth=1,
    )
    scroll = ttk.Scrollbar(khung, orient="vertical", command=text.yview)
    text.configure(yscrollcommand=scroll.set)
    text.grid(row=0, column=0, sticky="nsew")
    scroll.grid(row=0, column=1, sticky="ns")
    if chi_doc:
        text.configure(state="disabled")
    return khung, text


def dat_van_ban(text: tk.Text, noi_dung: str, chi_doc: bool = False) -> None:
    if chi_doc:
        text.configure(state="normal")
    text.delete("1.0", "end")
    text.insert("1.0", noi_dung or "")
    if chi_doc:
        text.configure(state="disabled")


def lay_van_ban(text: tk.Text) -> str:
    return text.get("1.0", "end").strip()
