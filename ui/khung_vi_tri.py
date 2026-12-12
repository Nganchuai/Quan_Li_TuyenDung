"""Tab **Vị trí tuyển dụng** – CRUD vị trí và yêu cầu kỹ năng (F01)."""

from __future__ import annotations

import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk

import cau_hinh
from hang_so import DEPARTMENTS, POSITION_STATUS, POSITION_STATUS_OPEN
from models.vi_tri import ViTri
from ui.dung_chung import xac_nhan, hien_loi
from ui.widgets.o_nhap_co_nhan import (
    HopChonCoNhan,
    ONgayCoNhan,
    ONhapCoNhan,
    OSoCoNhan,
    tao_van_ban_cuon,
    dat_van_ban,
)
from ui.widgets.bang import BangDuLieu, tao_sap_xep
from utils.ngoai_le import LoiNghiepVu, LoiTuyenDung, LoiKiemTra
from utils.kiem_tra_du_lieu import doc_so_nguyen, doc_tien


class KhungViTri(ttk.Frame):
    """Danh sách vị trí bên trái, form chi tiết bên phải."""

    CAC_COT = [
        ("id", "Mã", 64),
        ("title", "Tên vị trí", 170),
        ("department", "Phòng ban", 110),
        ("quantity", "SL", 42),
        ("salary", "Mức lương", 165),
        ("deadline", "Hạn nộp", 86),
        ("status", "Trạng thái", 96),
        ("owner", "Phụ trách", 90),
        ("applications", "Hồ sơ", 52),
    ]
    CHUA_GIAO = "— Chưa giao —"

    def __init__(self, master, ung_dung) -> None:
        super().__init__(master, padding=cau_hinh.KHOANG_CACH)
        self.ung_dung = ung_dung
        self.ngu_can = ung_dung.ngu_can
        self._cac_ky_nang: set[str] = set()
        self._editing_id: str = ""
        self._nhan_vien: dict[str, str] = {}
        self._build()
        self.lam_moi()

    # ------------------------------------------------------------------
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        thanh_cong_cu = ttk.Frame(self)
        thanh_cong_cu.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        thanh_cong_cu.columnconfigure(1, weight=1)

        ttk.Label(thanh_cong_cu, text="Tìm kiếm:").grid(row=0, column=0, padx=(0, 4))
        self.bien_tim_kiem = tk.StringVar()
        tim_kiem_o_nhap = ttk.Entry(thanh_cong_cu, textvariable=self.bien_tim_kiem, width=26)
        tim_kiem_o_nhap.grid(row=0, column=1, sticky="w")
        tim_kiem_o_nhap.bind("<Return>", lambda _e: self.lam_moi())
        tim_kiem_o_nhap.bind("<Control-f>", lambda _e: tim_kiem_o_nhap.focus_set())

        ttk.Label(thanh_cong_cu, text="Phòng ban:").grid(row=0, column=2, padx=(12, 4))
        self.bien_phong_ban = tk.StringVar(value="Tất cả")
        self.hop_chon_phong_ban = ttk.Combobox(
            thanh_cong_cu, textvariable=self.bien_phong_ban, width=18, state="readonly",
            values=["Tất cả", *DEPARTMENTS],
        )
        self.hop_chon_phong_ban.grid(row=0, column=3)
        self.hop_chon_phong_ban.bind("<<ComboboxSelected>>", lambda _e: self.lam_moi())

        self.only_mo_bien = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            thanh_cong_cu, text="Chỉ đang tuyển", variable=self.only_mo_bien,
            command=self.lam_moi,
        ).grid(row=0, column=4, padx=10)

        ttk.Button(thanh_cong_cu, text="Lọc", command=self.lam_moi).grid(row=0, column=5, padx=2)
        ttk.Button(thanh_cong_cu, text="Làm mới", command=self._dat_lai_form).grid(row=0, column=6, padx=2)

        paned = ttk.Panedwindow(self, orient="horizontal")
        paned.grid(row=1, column=0, sticky="nsew")

        left = ttk.Frame(paned)
        left.columnconfigure(0, weight=1)
        left.rowconfigure(0, weight=1)
        self.bang = BangDuLieu(left, self.CAC_COT, height=18)
        self.bang.grid(row=0, column=0, sticky="nsew")
        self.bang.tag_configure("open", foreground=cau_hinh.MAU_THANH_CONG)
        self.bang.tag_configure("paused", foreground=cau_hinh.MAU_CANH_BAO)
        self.bang.tag_configure("closed", foreground=cau_hinh.MAU_NHAT)
        tao_sap_xep(
            self.bang.cay,
            so_cac_cot=("quantity", "applications"),
            ngay_cac_cot=("deadline",),
        )
        self.bang.gan_chon(lambda _e: self._on_chon())
        paned.add(left, weight=3)

        right = ttk.Frame(paned, padding=(8, 0, 0, 0))
        right.columnconfigure(0, weight=1)
        right.columnconfigure(1, weight=1)
        paned.add(right, weight=2)

        ttk.Label(right, text="Thông tin vị trí", style="Section.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )

        self.tieu_de_o_nhap = ONhapCoNhan(right, "Tên vị trí", bat_buoc=True)
        self.tieu_de_o_nhap.grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=(0, 4))

        self.phong_ban_truong = HopChonCoNhan(right, "Phòng ban", DEPARTMENTS)
        self.phong_ban_truong.grid(row=2, column=0, sticky="ew", padx=(0, 4), pady=(0, 4))
        self.phong_ban_truong.set(DEPARTMENTS[0])
        self.so_luong_truong = OSoCoNhan(right, "Số lượng tuyển", 1, 99)
        self.so_luong_truong.grid(row=2, column=1, sticky="w", padx=(4, 0), pady=(0, 4))

        self.luong_toi_thieu_truong = ONhapCoNhan(right, "Lương tối thiểu (VNĐ)")
        self.luong_toi_thieu_truong.grid(row=3, column=0, sticky="ew", padx=(0, 4), pady=(0, 4))
        self.luong_toi_da_truong = ONhapCoNhan(right, "Lương tối đa (VNĐ)")
        self.luong_toi_da_truong.grid(row=3, column=1, sticky="ew", padx=(4, 0), pady=(0, 4))

        self.mo_ngay_truong = ONgayCoNhan(right, "Ngày mở tuyển")
        self.mo_ngay_truong.grid(row=4, column=0, sticky="w", padx=(0, 4), pady=(0, 4))
        self.han_chot_truong = ONgayCoNhan(right, "Hạn nộp hồ sơ")
        self.han_chot_truong.grid(row=4, column=1, sticky="w", padx=(4, 0), pady=(0, 4))

        self.kinh_nghiem_truong = OSoCoNhan(right, "Kinh nghiệm tối thiểu (năm)", 0, 20)
        self.kinh_nghiem_truong.grid(row=5, column=0, sticky="w", padx=(0, 4), pady=(0, 4))
        self.trang_thai_truong = HopChonCoNhan(right, "Trạng thái", POSITION_STATUS)
        self.trang_thai_truong.grid(row=5, column=1, sticky="ew", padx=(4, 0), pady=(0, 4))
        self.trang_thai_truong.set(POSITION_STATUS_OPEN)

        # Admin giao vị trí cho nhân viên; nhân viên chỉ thấy vị trí được giao.
        self.phu_trach_truong = HopChonCoNhan(right, "Nhân viên phụ trách", [self.CHUA_GIAO])
        self.phu_trach_truong.grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=(0, 4))
        self.phu_trach_truong.set(self.CHUA_GIAO)

        cac_ky_nang_box = ttk.LabelFrame(right, text="Yêu cầu kỹ năng", padding=6)
        cac_ky_nang_box.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(2, 4))
        cac_ky_nang_box.columnconfigure(0, weight=1)
        self.ky_nang_o_nhap = ttk.Entry(cac_ky_nang_box, width=18)
        self.ky_nang_o_nhap.grid(row=0, column=0, sticky="ew")
        self.ky_nang_o_nhap.bind("<Return>", lambda _e: self._add_ky_nang())
        ttk.Button(cac_ky_nang_box, text="+", width=3, command=self._add_ky_nang).grid(
            row=0, column=1, padx=2
        )
        ttk.Button(cac_ky_nang_box, text="Bớt", width=5, style="Danger.TButton",
                   command=self._xoa_ky_nang).grid(row=0, column=2)
        self.ky_nang_danh_sach = tk.Listbox(cac_ky_nang_box, height=3, exportselection=False,
                                     font=cau_hinh.CHU_CO_BAN)
        self.ky_nang_danh_sach.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(4, 0))

        mo_ta_box = ttk.LabelFrame(right, text="Mô tả công việc", padding=6)
        mo_ta_box.grid(row=7, column=0, columnspan=2, sticky="nsew", pady=(2, 4))
        mo_ta_box.columnconfigure(0, weight=1)
        mo_ta_box.rowconfigure(0, weight=1)
        self.khung_mo_ta, self.mo_ta_van_ban = tao_van_ban_cuon(
            mo_ta_box, height=3, width=30
        )
        self.khung_mo_ta.grid(row=0, column=0, sticky="nsew")

        self.nhan_thong_bao = ttk.Label(right, text="", style="Success.TLabel")
        self.nhan_thong_bao.grid(row=8, column=0, columnspan=2, sticky="w")

        cac_nut = ttk.Frame(right)
        cac_nut.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(2, 0))
        cac_nut.columnconfigure((0, 1, 2, 3), weight=1, uniform="nut")  # 4 nút chia đều, co cùng nhau

        self.nut_them = ttk.Button(
            cac_nut, text="Thêm", style="Accent.TButton", command=self._add
        )
        self.nut_them.grid(row=0, column=0, sticky="ew")
        self.nut_sua = ttk.Button(cac_nut, text="Sửa", command=self._cap_nhat)
        self.nut_sua.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        self.nut_xoa = ttk.Button(
            cac_nut, text="Xóa", style="Danger.TButton", command=self._delete
        )
        self.nut_xoa.grid(row=0, column=2, sticky="ew", padx=(4, 0))
        ttk.Button(cac_nut, text="Làm mới", command=self._dat_lai_form).grid(row=0, column=3, sticky="ew", padx=(4, 0))

        self._ung_tuyen_cac_quyen()

    # ------------------------------------------------------------------
    def _ung_tuyen_cac_quyen(self) -> None:
        self.nut_them.configure(
            state="normal" if self.ngu_can.co_quyen("position.create") else "disabled"
        )
        self.nut_sua.configure(
            state="normal" if self.ngu_can.co_quyen("position.edit") else "disabled"
        )
        self.nut_xoa.configure(
            state="normal" if self.ngu_can.co_quyen("position.delete") else "disabled"
        )

    # ------------------------------------------------------------------
    def on_hien(self) -> None:
        self.lam_moi()

    def lam_moi(self) -> None:
        """Nạp lại danh sách theo bộ lọc hiện tại."""
        cac_phong_ban = sorted({pos.phong_ban for pos in self.ngu_can.cac_vi_tri.items if pos.phong_ban})
        self._nhan_vien = {
            muc.ten_dang_nhap: f"{muc.ten_dang_nhap} – {muc.ho_ten}"
            for muc in self.ngu_can.xac_thuc.cac_nhan_vien_tuyen_dung()
        }
        self.phu_trach_truong.dat_cac_gia_tri([self.CHUA_GIAO, *self._nhan_vien.values()])
        self.hop_chon_phong_ban.configure(values=["Tất cả", *DEPARTMENTS, *cac_phong_ban])

        cac_vi_tri = self.ngu_can.cac_vi_tri.filter(
            tu_khoa=self.bien_tim_kiem.get(),
            phong_ban=self.bien_phong_ban.get(),
            chi_xem_dang_mo=self.only_mo_bien.get(),
        )
        da_chon = self.bang.iid_da_chon()
        self.bang.clear()
        for index, vi_tri in enumerate(cac_vi_tri):
            nhan_the = "open" if vi_tri.dang_mo() else (
                "paused" if vi_tri.trang_thai == "Tạm dừng" else "closed"
            )
            self.bang.insert(
                (
                    vi_tri.id,
                    vi_tri.title,
                    vi_tri.phong_ban,
                    vi_tri.so_luong,
                    vi_tri.luong_khoang_van_ban,
                    vi_tri.han_chot.strftime("%d/%m/%Y") if vi_tri.han_chot else "—",
                    vi_tri.trang_thai,
                    vi_tri.nguoi_phu_trach or "—",
                    self.ngu_can.cac_vi_tri.dem_ho_so(vi_tri.id),
                ),
                iid=vi_tri.id,
                tags=(nhan_the, "even" if index % 2 == 0 else "odd"),
            )
        if da_chon and self.bang.cay.exists(da_chon):
            self.bang.cay.selection_set(da_chon)
        self._cap_nhat_thong_bao("")

    # ------------------------------------------------------------------
    def _on_chon(self) -> None:
        vi_tri_id = self.bang.iid_da_chon()
        if not vi_tri_id:
            return
        vi_tri = self.ngu_can.cac_vi_tri.tim(vi_tri_id)
        if vi_tri is None:
            return
        self._editing_id = vi_tri.id
        self.tieu_de_o_nhap.set(vi_tri.title)
        self.phong_ban_truong.set(vi_tri.phong_ban)
        self.so_luong_truong.set(vi_tri.so_luong)
        self.luong_toi_thieu_truong.set(vi_tri.luong_toi_thieu or "")
        self.luong_toi_da_truong.set(vi_tri.luong_toi_da or "")
        self.mo_ngay_truong.dat_ngay(vi_tri.ngay_mo)
        self.han_chot_truong.dat_ngay(vi_tri.han_chot)
        self.kinh_nghiem_truong.set(vi_tri.so_nam_kinh_nghiem_toi_thieu)
        self.trang_thai_truong.set(vi_tri.trang_thai)
        self.phu_trach_truong.set(
            self._nhan_vien.get(vi_tri.nguoi_phu_trach, vi_tri.nguoi_phu_trach or self.CHUA_GIAO)
        )
        self._cac_ky_nang = vi_tri.requirements
        self._lam_moi_ky_nang_danh_sach()
        dat_van_ban(self.mo_ta_van_ban, vi_tri.mo_ta)

    def _dat_lai_form(self) -> None:
        self._editing_id = ""
        self.tieu_de_o_nhap.set("")
        self.phong_ban_truong.set(DEPARTMENTS[0])
        self.so_luong_truong.set(1)
        self.luong_toi_thieu_truong.set("")
        self.luong_toi_da_truong.set("")
        self.mo_ngay_truong.dat_ngay(date.today())
        self.han_chot_truong.dat_ngay(date.today() + timedelta(days=30))
        self.kinh_nghiem_truong.set(0)
        self.trang_thai_truong.set(POSITION_STATUS_OPEN)
        self.phu_trach_truong.set(self.CHUA_GIAO)
        self._cac_ky_nang = set()
        self._lam_moi_ky_nang_danh_sach()
        dat_van_ban(self.mo_ta_van_ban, "")
        self.ky_nang_o_nhap.delete(0, "end")
        self.bang.cay.selection_remove(self.bang.cay.selection())
        self.tieu_de_o_nhap.focus()
        self._cap_nhat_thong_bao("")

    # ------------------------------------------------------------------
    def _add_ky_nang(self) -> None:
        ky_nang = self.ky_nang_o_nhap.get().strip()
        if not ky_nang:
            return
        self._cac_ky_nang.add(ky_nang)
        self.ky_nang_o_nhap.delete(0, "end")
        self._lam_moi_ky_nang_danh_sach()

    def _xoa_ky_nang(self) -> None:
        lua_chon = self.ky_nang_danh_sach.curselection()
        if not lua_chon:
            return
        ky_nang = self.ky_nang_danh_sach.get(lua_chon[0])
        self._cac_ky_nang.discard(ky_nang)
        self._lam_moi_ky_nang_danh_sach()

    def _lam_moi_ky_nang_danh_sach(self) -> None:
        self.ky_nang_danh_sach.delete(0, "end")
        for ky_nang in sorted(self._cac_ky_nang):
            self.ky_nang_danh_sach.insert("end", ky_nang)

    # ------------------------------------------------------------------
    def _collect(self) -> ViTri:
        title = self.tieu_de_o_nhap.get()
        if not title:
            raise LoiKiemTra("Vui lòng nhập tên vị trí.")

        so_luong = doc_so_nguyen(self.so_luong_truong.get(), "Số lượng tuyển", 1, 999)
        luong_toi_thieu = doc_tien(self.luong_toi_thieu_truong.get() or "0", "Lương tối thiểu")
        luong_toi_da = doc_tien(self.luong_toi_da_truong.get() or "0", "Lương tối đa")
        ngay_mo = self.mo_ngay_truong.lay_ngay()
        han_chot = self.han_chot_truong.lay_ngay()
        if ngay_mo and han_chot and han_chot < ngay_mo:
            raise LoiKiemTra("Hạn nộp hồ sơ phải sau hoặc bằng ngày mở tuyển.")
        kinh_nghiem = doc_so_nguyen(self.kinh_nghiem_truong.get() or "0", "Kinh nghiệm tối thiểu", 0, 50)

        existing = self.ngu_can.cac_vi_tri.tim(self._editing_id) if self._editing_id else None
        vi_tri = existing or ViTri()
        vi_tri.title = title
        vi_tri.phong_ban = self.phong_ban_truong.get() or DEPARTMENTS[0]
        vi_tri.so_luong = so_luong
        vi_tri.requirements = self._cac_ky_nang
        vi_tri.luong_toi_thieu = luong_toi_thieu
        vi_tri.luong_toi_da = luong_toi_da
        vi_tri.ngay_mo = ngay_mo
        vi_tri.han_chot = han_chot
        vi_tri.trang_thai = self.trang_thai_truong.get() or POSITION_STATUS_OPEN
        vi_tri.so_nam_kinh_nghiem_toi_thieu = kinh_nghiem
        phu_trach = self.phu_trach_truong.get()
        vi_tri.nguoi_phu_trach = "" if phu_trach == self.CHUA_GIAO else phu_trach.split(" – ", 1)[0]
        vi_tri.mo_ta = self.mo_ta_van_ban.get("1.0", "end").strip()
        return vi_tri

    def _add(self) -> None:
        try:
            vi_tri = self._collect()
            self.ngu_can.cac_vi_tri.kiem_tra_tieu_de_duy_nhat(vi_tri.title)
            self.ngu_can.cac_vi_tri.add(vi_tri)
        except LoiNghiepVu as exc:
            if not xac_nhan(self, f"{exc}\n\nVẫn tiếp tục thêm vị trí này?"):
                return
            try:
                self.ngu_can.cac_vi_tri.add(self._collect())
            except LoiTuyenDung as ben_trong:
                hien_loi(self, ben_trong)
                return
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return

        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        self._cap_nhat_thong_bao(f"Đã thêm vị trí {vi_tri.id}.")
        self._editing_id = vi_tri.id
        self._chon_dong(vi_tri.id)

    def _cap_nhat(self) -> None:
        if not self._editing_id:
            self._cap_nhat_thong_bao("Hãy chọn một vị trí để sửa.", error=True)
            return
        try:
            vi_tri = self._collect()
            self.ngu_can.cac_vi_tri.update(vi_tri)
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        self._cap_nhat_thong_bao(f"Đã cập nhật vị trí {vi_tri.id}.")
        self._chon_dong(vi_tri.id)

    def _delete(self) -> None:
        vi_tri_id = self.bang.iid_da_chon() or self._editing_id
        if not vi_tri_id:
            self._cap_nhat_thong_bao("Hãy chọn một vị trí để xóa.", error=True)
            return
        vi_tri = self.ngu_can.cac_vi_tri.tim(vi_tri_id)
        if vi_tri is None:
            return
        if not xac_nhan(self, f"Xóa vị trí “{vi_tri.title}” ({vi_tri.id})?"):
            return
        try:
            self.ngu_can.cac_vi_tri.delete(vi_tri.id)
        except LoiNghiepVu as exc:
            if not xac_nhan(self, f"{exc}\n\nXóa kèm toàn bộ hồ sơ và lịch phỏng vấn của vị trí này?"):
                return
            try:
                self.ngu_can.cac_vi_tri.delete(vi_tri.id, cascade=True)
            except LoiTuyenDung as ben_trong:
                hien_loi(self, ben_trong)
                return
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return
        self._dat_lai_form()
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        self.ung_dung.dat_trang_thai(f"Đã xóa vị trí {vi_tri_id}")

    # ------------------------------------------------------------------
    def _chon_dong(self, vi_tri_id: str) -> None:
        if self.bang.cay.exists(vi_tri_id):
            self.bang.cay.selection_set(vi_tri_id)
            self.bang.cay.see(vi_tri_id)
            self._on_chon()

    def _cap_nhat_thong_bao(self, thong_bao: str, error: bool = False) -> None:
        self.nhan_thong_bao.configure(
            text=thong_bao, style="Danger.TLabel" if error else "Success.TLabel"
        )
        if thong_bao and not error:
            self.ung_dung.dat_trang_thai(thong_bao)
            self.after(4000, lambda: self.nhan_thong_bao.configure(text=""))
