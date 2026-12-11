"""``CandidateCard`` – custom widget kế thừa ``tk.Frame`` (yêu cầu thành phần nâng cao)."""

from __future__ import annotations

import tkinter as tk

import cau_hinh
from hang_so import STAGE_COLORS
from utils.kiem_tra_du_lieu import ki_tu_dau, cat_ngan

_CAC_MAU_ANH_DAI_DIEN = (
    "#1F4E79", "#117A65", "#7D3C98", "#B9770E", "#A93226",
    "#2471A3", "#148F77", "#884EA0", "#CA6F1E", "#2E4053",
)


class TheUngVien(tk.Frame):
    """Thẻ hiển thị tóm tắt một ứng viên (avatar + tên + badge + kỹ năng)."""

    def __init__(
        self,
        master,
        ung_vien=None,
        ho_so=None,
        on_click=None,
        on_double_click=None,
        width: int = 300,
        height: int = 124,
        **kwargs,
    ) -> None:
        kwargs.setdefault("bg", cau_hinh.MAU_THE)
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("highlightbackground", "#D5DBDB")
        kwargs.setdefault("relief", "flat")
        self._on_click = on_click
        self._on_double_click = on_double_click
        self._da_chon = False
        super().__init__(master, **kwargs)

        self._bg_widgets: list[tk.Widget] = []
        self.columnconfigure(1, weight=1)
        # Kích thước cố định để các thẻ xếp lưới đều nhau (grid_propagate tắt).
        self.configure(width=width, height=height)
        self.grid_propagate(False)

        # Avatar: Canvas vẽ hình tròn + chữ cái đầu
        self._avatar = tk.Canvas(self, width=46, height=46, highlightthickness=0,
                                 bg=cau_hinh.MAU_THE)
        self._avatar.grid(row=0, column=0, rowspan=2, padx=(10, 8), pady=(10, 4), sticky="n")

        self._ten_nhan = tk.Label(
            self, text="", font=cau_hinh.CHU_DAM, bg=cau_hinh.MAU_THE,
            fg="#1B2631", anchor="w",
        )
        self._ten_nhan.grid(row=0, column=1, sticky="ew", pady=(10, 0))

        self._nhan_hieu = tk.Label(
            self, text="", font=cau_hinh.CHU_NHO, bg="#D5DBDB", fg="white",
            padx=6, pady=1,
        )
        self._nhan_hieu.grid(row=0, column=2, sticky="e", padx=(4, 10), pady=(10, 0))

        self._sub_nhan = tk.Label(
            self, text="", font=cau_hinh.CHU_NHO, bg=cau_hinh.MAU_THE,
            fg=cau_hinh.MAU_NHAT, anchor="w", justify="left",
        )
        self._sub_nhan.grid(row=1, column=1, columnspan=2, sticky="ew", pady=(1, 0))

        self._cac_ky_nang_khung = tk.Frame(self, bg=cau_hinh.MAU_THE)
        self._cac_ky_nang_khung.grid(row=2, column=0, columnspan=3, sticky="ew",
                                padx=10, pady=(6, 10))

        self._bg_widgets = [self, self._avatar, self._ten_nhan,
                            self._sub_nhan, self._cac_ky_nang_khung]
        self._bind_cac_su_kien(self)

        if ung_vien is not None:
            self.dat_du_lieu(ung_vien, ho_so)

    # ------------------------------------------------------------------
    def dat_du_lieu(self, ung_vien, ho_so=None) -> None:
        """Cập nhật nội dung thẻ theo ứng viên + hồ sơ ứng tuyển (nếu có)."""
        self._ung_vien = ung_vien
        self._ho_so = ho_so
        if ung_vien is None:
            self._ten_nhan.configure(text="(Chưa chọn ứng viên)")
            self._sub_nhan.configure(text="")
            self._nhan_hieu.configure(text="", bg="#D5DBDB")
            self._avatar.delete("all")
            for child in self._cac_ky_nang_khung.winfo_children():
                child.destroy()
            return

        self._ten_nhan.configure(text=cat_ngan(ung_vien.ho_ten, 28))
        tuoi = ung_vien.tuoi()
        tuoi_van_ban = f"{tuoi} tuổi" if tuoi is not None else "—"
        self._sub_nhan.configure(
            text=f"{ung_vien.email}\n{ung_vien.dien_thoai} · {ung_vien.nguon} · {tuoi_van_ban}"
        )

        if ho_so is not None:
            nhan_hieu_van_ban = ho_so.giai_doan
            color = STAGE_COLORS.get(ho_so.giai_doan, "#5D6D7E")
            if ho_so.da_ket_thuc:
                nhan_hieu_van_ban = ho_so.trang_thai
                color = STAGE_COLORS.get(ho_so.trang_thai, color)
            self._nhan_hieu.configure(text=nhan_hieu_van_ban, bg=color)
        else:
            self._nhan_hieu.configure(text="Chưa ứng tuyển", bg="#95A5A6")

        self._draw_avatar(ung_vien.ho_ten)

        for child in self._cac_ky_nang_khung.winfo_children():
            child.destroy()
        cac_ky_nang = sorted(ung_vien.cac_ky_nang)[:3]
        if cac_ky_nang:
            for index, ky_nang in enumerate(cac_ky_nang):
                nhan_the = tk.Label(
                    self._cac_ky_nang_khung, text=cat_ngan(ky_nang, 14), font=cau_hinh.CHU_NHO,
                    bg="#EAF2F8", fg=cau_hinh.MAU_CHINH, padx=5, pady=1,
                )
                nhan_the.grid(row=0, column=index, padx=(0, 4), sticky="w")
                self._bg_widgets.append(nhan_the)
                self._bind_cac_su_kien(nhan_the)
        else:
            tk.Label(
                self._cac_ky_nang_khung, text="Chưa cập nhật kỹ năng",
                font=cau_hinh.CHU_NHO, bg=cau_hinh.MAU_THE, fg=cau_hinh.MAU_NHAT,
            ).grid(row=0, column=0, sticky="w")

    # ------------------------------------------------------------------
    def dat_da_chon(self, da_chon: bool) -> None:
        """Đổi viền khi thẻ được chọn."""
        self._da_chon = da_chon
        self.configure(
            highlightbackground=cau_hinh.MAU_CHINH if da_chon else "#D5DBDB",
            highlightthickness=2 if da_chon else 1,
            bg="#F0F6FF" if da_chon else cau_hinh.MAU_THE,
        )
        for widget in self._bg_widgets:
            try:
                widget.configure(bg="#F0F6FF" if da_chon else cau_hinh.MAU_THE)
            except tk.TclError:
                pass

    @property
    def da_chon(self) -> bool:
        return self._da_chon

    @property
    def ung_vien(self):
        """Ứng viên đang được hiển thị trên thẻ (hoặc ``None``)."""
        return getattr(self, "_ung_vien", None)

    @property
    def ho_so(self):
        """Hồ sơ ứng tuyển đang được hiển thị trên thẻ (hoặc ``None``)."""
        return getattr(self, "_ho_so", None)

    def _draw_avatar(self, name: str) -> None:
        self._avatar.delete("all")
        color = _CAC_MAU_ANH_DAI_DIEN[sum(ord(char) for char in (name or "?")) % len(_CAC_MAU_ANH_DAI_DIEN)]
        self._avatar.configure(bg=cau_hinh.MAU_THE)
        self._avatar.create_oval(2, 2, 44, 44, fill=color, outline=color)
        self._avatar.create_text(23, 23, text=ki_tu_dau(name), fill="white",
                                 font=(cau_hinh.HO_CHU, 14, "bold"))

    # ------------------------------------------------------------------
    def _bind_cac_su_kien(self, widget: tk.Widget) -> None:
        widget.bind("<Enter>", self._on_enter)
        widget.bind("<Leave>", self._on_leave)
        widget.bind("<Button-1>", self._on_click_su_kien)
        widget.bind("<Double-1>", self._on_double_su_kien)
        for child in widget.winfo_children():
            self._bind_cac_su_kien(child)

    def _on_enter(self, _su_kien=None) -> None:
        if not self._da_chon:
            self.configure(highlightbackground=cau_hinh.MAU_CHINH_NHAT)

    def _on_leave(self, _su_kien=None) -> None:
        if not self._da_chon:
            self.configure(highlightbackground="#D5DBDB")

    def _on_click_su_kien(self, _su_kien=None) -> None:
        self.dat_da_chon(True)
        if callable(self._on_click):
            ung_vien = getattr(self, "_ung_vien", None)
            self._on_click(ung_vien)

    def _on_double_su_kien(self, _su_kien=None) -> None:
        if callable(self._on_double_click):
            self._on_double_click(getattr(self, "_ung_vien", None))
