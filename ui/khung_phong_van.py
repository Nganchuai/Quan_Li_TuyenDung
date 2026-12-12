"""Tab **Lịch phỏng vấn** – đặt lịch (DateEntry) và nhập đánh giá (F05, F06)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import cau_hinh
from hang_so import (
    INTERVIEW_ROUNDS,
    INTERVIEW_TYPE_OFFLINE,
    INTERVIEW_TYPE_ONLINE,
    MAX_SCORE,
    MIN_SCORE,
    RESULT_FAIL,
    RESULT_PASS,
)
from ui.dung_chung import ho_so_nhan, xac_nhan, hien_loi, showinfo
from ui.widgets.o_nhap_co_nhan import (
    HopChonCoNhan,
    ONgayCoNhan,
    ONhapCoNhan,
    tao_van_ban_cuon,
    dat_van_ban,
)
from ui.widgets.bang import BangDuLieu
from utils.ngoai_le import LoiTuyenDung, LoiKiemTra
from utils.kiem_tra_du_lieu import (
    combine,
    thoi_gian_sang_chuoi,
    dinh_dang_diem,
    doc_so_nguyen,
)

TAT_CA_VONG = "Tất cả vòng"


class KhungPhongVan(ttk.Frame):
    """Form lập lịch, danh sách lịch và khung đánh giá."""

    CAC_COT = [
        ("id", "Mã", 62),
        ("candidate", "Ứng viên", 140),
        ("position", "Vị trí", 130),
        ("round", "Vòng", 105),
        ("time", "Thời gian", 110),
        ("interviewer", "Người PV", 110),
        ("type", "Hình thức", 80),
        ("status", "Trạng thái", 90),
        ("score", "Điểm/KQ", 80),
    ]

    def __init__(self, master, ung_dung) -> None:
        super().__init__(master, padding=cau_hinh.KHOANG_CACH)
        self.ung_dung = ung_dung
        self.ngu_can = ung_dung.ngu_can
        self._ho_so_cac_tuy_chon: dict[str, str] = {}  # nhãn → mã hồ sơ
        self._vong_cua_ho_so: dict[str, str] = {}  # mã hồ sơ → vòng hiện tại
        self._da_chon_id: str = ""
        self._build()
        self.lam_moi()

    # ------------------------------------------------------------------
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # --- Bộ lọc -----------------------------------------------------
        thanh_loc = ttk.Frame(self)
        thanh_loc.grid(row=0, column=0, sticky="ew", pady=(0, 4))
        thanh_loc.columnconfigure(4, weight=1)

        self.loc_from = ONgayCoNhan(thanh_loc, "Từ ngày")
        self.loc_from.grid(row=0, column=0, padx=(0, 6))
        self.loc_to = ONgayCoNhan(thanh_loc, "Đến ngày")
        self.loc_to.grid(row=0, column=1, padx=(0, 8))
        ttk.Button(thanh_loc, text="Lọc", command=self.lam_moi).grid(row=0, column=2, padx=(0, 4))
        ttk.Button(thanh_loc, text="Làm mới", command=self._dat_lai_form).grid(row=0, column=3)
        ttk.Label(
            thanh_loc, text="Chọn một dòng để nhập đánh giá", style="Hint.TLabel"
        ).grid(row=0, column=4, sticky="e")

        # --- Form lập lịch ---------------------------------------------
        form = ttk.LabelFrame(self, text="Lập lịch phỏng vấn", padding=8)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 4))
        for column in range(4):
            form.columnconfigure(column, weight=1)

        self.ho_so_truong = HopChonCoNhan(
            form, "Hồ sơ ứng tuyển (ứng viên · vị trí · vòng hiện tại)", [], bat_buoc=True
        )
        self.ho_so_truong.grid(row=0, column=0, columnspan=3, sticky="ew", padx=(0, 6))

        # Vòng phỏng vấn = vòng hiện tại của hồ sơ; chọn vòng để lọc danh sách hồ sơ.
        self.vong_truong = HopChonCoNhan(form, "Vòng phỏng vấn", [TAT_CA_VONG, *INTERVIEW_ROUNDS])
        self.vong_truong.grid(row=0, column=3, sticky="ew")
        self.vong_truong.set(TAT_CA_VONG)
        self.vong_truong.widget.bind("<<ComboboxSelected>>", lambda _e: self._on_doi_vong())
        self.ho_so_truong.widget.bind("<<ComboboxSelected>>", lambda _e: self._on_doi_ho_so())

        self.ngay_truong = ONgayCoNhan(form, "Ngày phỏng vấn", bat_buoc=True)
        self.ngay_truong.grid(row=1, column=0, sticky="w", padx=(0, 6))
        self.ngay_truong.dat_ngay(None)

        thoi_gian_khung = ttk.Frame(form)
        thoi_gian_khung.grid(row=1, column=1, sticky="w", padx=(0, 6))
        ttk.Label(thoi_gian_khung, text="Giờ (HH:MM)").grid(row=0, column=0, columnspan=3, sticky="w")
        self.gio_spin = ttk.Spinbox(thoi_gian_khung, from_=0, to=23, width=4)
        self.gio_spin.set("09")
        self.gio_spin.grid(row=1, column=0, pady=(2, 0))
        ttk.Label(thoi_gian_khung, text=":").grid(row=1, column=1)
        self.phut_spin = ttk.Spinbox(thoi_gian_khung, from_=0, to=59, increment=5, width=4)
        self.phut_spin.set("00")
        self.phut_spin.grid(row=1, column=2, pady=(2, 0))

        # Người phỏng vấn = nhân viên phụ trách vị trí: tự điền khi chọn hồ sơ, không gõ tay.
        self.nguoi_phong_van_truong = ONhapCoNhan(form, "Người phỏng vấn (phụ trách)")
        self.nguoi_phong_van_truong.grid(row=1, column=2, sticky="ew", padx=(0, 6))
        self.nguoi_phong_van_truong.widget.configure(state="readonly")

        loai_khung = ttk.Frame(form)
        loai_khung.grid(row=1, column=3, sticky="w")
        ttk.Label(loai_khung, text="Hình thức").grid(row=0, column=0, columnspan=2, sticky="w")
        self.loai_bien = tk.StringVar(value=INTERVIEW_TYPE_ONLINE)
        ttk.Radiobutton(
            loai_khung, text="Trực tuyến", value=INTERVIEW_TYPE_ONLINE,
            variable=self.loai_bien, command=self._chuyen_doi_dia_diem,
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))
        ttk.Radiobutton(
            loai_khung, text="Tại văn phòng", value=INTERVIEW_TYPE_OFFLINE,
            variable=self.loai_bien, command=self._chuyen_doi_dia_diem,
        ).grid(row=1, column=1, sticky="w", padx=(6, 0), pady=(2, 0))

        self.dia_diem_container = ttk.Frame(form)
        self.dia_diem_container.grid(row=2, column=0, columnspan=2, sticky="ew", padx=(0, 6))
        self.dia_diem_container.columnconfigure(0, weight=1)

        self.truong_dia_diem = ONhapCoNhan(self.dia_diem_container, "Link họp")
        self.truong_dia_diem.grid(row=0, column=0, sticky="ew")
        self.truong_phong = ONhapCoNhan(self.dia_diem_container, "Phòng họp")
        self.truong_phong.grid(row=0, column=0, sticky="ew")
        self.truong_phong.grid_remove()
        self.truong_dia_chi = ONhapCoNhan(self.dia_diem_container, "Địa chỉ")
        self.truong_dia_chi.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        self.truong_dia_chi.grid_remove()

        self.ghi_chu_truong = ONhapCoNhan(form, "Ghi chú")
        self.ghi_chu_truong.grid(row=2, column=2, sticky="ew", padx=(0, 6))

        # Nút thao tác đặt cùng hàng với Ghi chú để bảng lịch bên dưới đủ chỗ hiển thị.
        thanh_thao_tac = ttk.Frame(form)
        thanh_thao_tac.grid(row=2, column=3, sticky="se")
        ttk.Button(thanh_thao_tac, text="Đặt lịch", style="Accent.TButton", width=8,
                   command=self._lich).grid(row=0, column=0, padx=(0, 4))
        ttk.Button(thanh_thao_tac, text="Dời lịch", width=8, command=self._reschedule).grid(
            row=0, column=1, padx=(0, 4)
        )
        ttk.Button(thanh_thao_tac, text="Hủy lịch", style="Danger.TButton", width=8,
                   command=self._huy).grid(row=0, column=2)

        # --- Danh sách lịch --------------------------------------------
        self.bang = BangDuLieu(self, self.CAC_COT, height=7)
        self.bang.grid(row=2, column=0, sticky="nsew", pady=(0, 4))
        self.bang.tag_configure("scheduled", foreground=cau_hinh.MAU_CHINH)
        self.bang.tag_configure("done", foreground=cau_hinh.MAU_THANH_CONG)
        self.bang.tag_configure("cancelled", foreground=cau_hinh.MAU_NHAT)
        self.bang.gan_chon(lambda _e: self._on_chon())

        # --- Đánh giá ---------------------------------------------------
        danh_gia_box = ttk.LabelFrame(self, text="Đánh giá buổi phỏng vấn đang chọn", padding=8)
        danh_gia_box.grid(row=3, column=0, sticky="ew")
        # Điểm | Kết quả | Nhận xét | Lưu trên cùng một hàng để bảng lịch phía trên còn chỗ hiển thị.
        danh_gia_box.columnconfigure(2, weight=1)

        diem_khung = ttk.Frame(danh_gia_box)
        diem_khung.grid(row=0, column=0, sticky="w", padx=(0, 12))
        ttk.Label(diem_khung, text=f"Điểm ({MIN_SCORE:g}–{MAX_SCORE:g})").grid(
            row=0, column=0, sticky="w"
        )
        self.diem_bien = tk.DoubleVar(value=7.0)
        self.diem_scale = ttk.Scale(
            diem_khung, from_=MIN_SCORE, to=MAX_SCORE, variable=self.diem_bien,
            orient="horizontal", length=180, command=self._on_diem_doi,
        )
        self.diem_scale.grid(row=1, column=0, sticky="w")
        self.diem_nhan = ttk.Label(diem_khung, text="7/10", style="Section.TLabel")
        self.diem_nhan.grid(row=1, column=1, padx=(6, 0))

        ket_qua_khung = ttk.Frame(danh_gia_box)
        ket_qua_khung.grid(row=0, column=1, sticky="w", padx=(0, 12))
        ttk.Label(ket_qua_khung, text="Kết quả").grid(row=0, column=0, columnspan=2, sticky="w")
        self.bien_ket_qua = tk.StringVar(value=RESULT_PASS)
        ttk.Radiobutton(
            ket_qua_khung, text="Đạt", value=RESULT_PASS, variable=self.bien_ket_qua
        ).grid(row=1, column=0, sticky="w")
        ttk.Radiobutton(
            ket_qua_khung, text="Không đạt", value=RESULT_FAIL, variable=self.bien_ket_qua
        ).grid(row=1, column=1, sticky="w", padx=(8, 0))

        luu_khung = ttk.Frame(danh_gia_box)
        luu_khung.grid(row=0, column=3, sticky="e", padx=(10, 0))
        self.danh_gia_trang_thai = ttk.Label(luu_khung, text="", style="Hint.TLabel")
        self.danh_gia_trang_thai.grid(row=0, column=0, sticky="e", pady=(0, 2))
        ttk.Button(
            luu_khung, text="Lưu đánh giá", style="Accent.TButton", command=self._luu_danh_gia
        ).grid(row=1, column=0, sticky="e")

        self.khung_binh_luan, self.binh_luan_van_ban = tao_van_ban_cuon(
            danh_gia_box, height=2, width=30
        )
        self.khung_binh_luan.grid(row=0, column=2, sticky="ew")
        self.khung_binh_luan.columnconfigure(0, weight=1)

        self._dat_danh_gia_state(False)
        self._chuyen_doi_dia_diem()

    # ------------------------------------------------------------------
    def _chuyen_doi_dia_diem(self) -> None:
        online = self.loai_bien.get() == INTERVIEW_TYPE_ONLINE
        if online:
            self.truong_phong.grid_remove()
            self.truong_dia_chi.grid_remove()
            self.truong_dia_diem.grid(row=0, column=0, sticky="ew")
            self.truong_dia_diem.dat_nhan("Link họp")
        else:
            self.truong_dia_diem.grid_remove()
            self.truong_phong.grid(row=0, column=0, sticky="ew")
            self.truong_dia_chi.grid(row=1, column=0, sticky="ew", pady=(2, 0))

    # ------------------------------------------------------------------
    def on_hien(self) -> None:
        self.lam_moi()

    def lam_moi(self) -> None:
        """Nạp lại danh sách hồ sơ cho Combobox và danh sách lịch."""
        self._tai_ho_so_cac_tuy_chon()

        ngay_from = self.loc_from.get() or None
        ngay_to = self.loc_to.get() or None
        try:
            cac_phong_van = self.ngu_can.cac_phong_van.filter(ngay_from, ngay_to)
        except LoiKiemTra:
            cac_phong_van = self.ngu_can.cac_phong_van.filter()

        da_chon = self.bang.iid_da_chon()
        self.bang.clear()
        for index, phong_van in enumerate(cac_phong_van):
            ho_so = self.ngu_can.cac_ho_so.tim(phong_van.ho_so_id)
            ung_vien = self.ngu_can.cac_ung_vien.tim(ho_so.ung_vien_id) if ho_so else None
            vi_tri = self.ngu_can.cac_vi_tri.tim(ho_so.vi_tri_id) if ho_so else None
            danh_gia = phong_van.danh_gia
            diem_van_ban = (
                f"{dinh_dang_diem(danh_gia.diem)} · {danh_gia.result}"
                if danh_gia else "—"
            )
            nhan_the = (
                "cancelled" if phong_van.la_da_huy
                else "done" if danh_gia else "scheduled"
            )
            self.bang.insert(
                (
                    phong_van.id,
                    ung_vien.ho_ten if ung_vien else (ho_so.ung_vien_id if ho_so else "—"),
                    vi_tri.title if vi_tri else "—",
                    phong_van.ten_vong,
                    thoi_gian_sang_chuoi(phong_van.when),
                    phong_van.nguoi_phong_van,
                    phong_van.loai_nhan,
                    phong_van.trang_thai,
                    diem_van_ban,
                ),
                iid=phong_van.id,
                tags=(nhan_the, "even" if index % 2 == 0 else "odd"),
            )

        if da_chon and self.bang.cay.exists(da_chon):
            self.bang.cay.selection_set(da_chon)
            self.bang.cay.see(da_chon)
        self._on_chon()

    def _tai_ho_so_cac_tuy_chon(self) -> None:
        """Chỉ liệt kê hồ sơ đang ở một vòng phỏng vấn (lọc theo vòng đang chọn)."""
        hien_tai = self.ho_so_truong.get()
        vong = self.vong_truong.get()
        cac_tuy_chon = {}
        self._vong_cua_ho_so = {}
        for ho_so in sorted(
            self.ngu_can.cac_ho_so.hoat_dong_cac_ho_so(), key=lambda muc: muc.id
        ):
            if ho_so.giai_doan not in INTERVIEW_ROUNDS:
                continue
            if vong != TAT_CA_VONG and ho_so.giai_doan != vong:
                continue
            ung_vien = self.ngu_can.cac_ung_vien.tim(ho_so.ung_vien_id)
            vi_tri = self.ngu_can.cac_vi_tri.tim(ho_so.vi_tri_id)
            label = f"{ho_so_nhan(ho_so, ung_vien, vi_tri)} · {ho_so.giai_doan}"
            cac_tuy_chon[label] = ho_so.id
            self._vong_cua_ho_so[ho_so.id] = ho_so.giai_doan
        self._ho_so_cac_tuy_chon = cac_tuy_chon
        values = list(cac_tuy_chon.keys())
        self.ho_so_truong.dat_cac_gia_tri(values)
        # Không tự chọn hồ sơ đầu tiên: vòng chỉ đồng bộ khi người dùng chọn hồ sơ.
        self.ho_so_truong.set(hien_tai if hien_tai in cac_tuy_chon else "")

    def _on_doi_vong(self) -> None:
        """Đổi vòng → chỉ hiện ứng viên đang ở vòng đó."""
        self._tai_ho_so_cac_tuy_chon()

    def _on_doi_ho_so(self) -> None:
        """Chọn hồ sơ → vòng phỏng vấn tự nhảy về vòng hiện tại của ứng viên."""
        ho_so_id = self._ho_so_cac_tuy_chon.get(self.ho_so_truong.get(), "")
        self.nguoi_phong_van_truong.set(self.ngu_can.cac_phong_van.ten_nguoi_phong_van(ho_so_id))
        vong = self._vong_cua_ho_so.get(ho_so_id)
        if vong:
            self.vong_truong.set(vong)
            self._tai_ho_so_cac_tuy_chon()

    def chon_san_ho_so(self, ho_so_id: str) -> None:
        """Mở từ Pipeline: chọn sẵn hồ sơ và đúng vòng hiện tại của nó."""
        ho_so = self.ngu_can.cac_ho_so.tim(ho_so_id)
        if ho_so is None:
            return
        if ho_so.da_ket_thuc or ho_so.giai_doan not in INTERVIEW_ROUNDS:
            showinfo(
                self,
                f"Hồ sơ {ho_so.id} đang ở giai đoạn “{ho_so.giai_doan}” nên chưa thể đặt lịch "
                f"phỏng vấn.\nCác vòng phỏng vấn: {', '.join(INTERVIEW_ROUNDS)}.",
            )
            return
        self.vong_truong.set(ho_so.giai_doan)
        self._tai_ho_so_cac_tuy_chon()
        for label, ung_dung_id in self._ho_so_cac_tuy_chon.items():
            if ung_dung_id == ho_so_id:
                self.ho_so_truong.set(label)
                self.nguoi_phong_van_truong.set(self.ngu_can.cac_phong_van.ten_nguoi_phong_van(ho_so_id))
                self.ngay_truong.widget.focus_set()
                return

    # ------------------------------------------------------------------
    def _da_chon_phong_van(self):
        iid = self.bang.iid_da_chon()
        return self.ngu_can.cac_phong_van.tim(iid) if iid else None

    def _on_chon(self) -> None:
        phong_van = self._da_chon_phong_van()
        if phong_van is None:
            self._da_chon_id = ""
            self._dat_danh_gia_state(False)
            self.danh_gia_trang_thai.configure(text="")
            return

        self._da_chon_id = phong_van.id
        self._dat_danh_gia_state(not phong_van.la_da_huy)
        if phong_van.danh_gia:
            self.diem_bien.set(phong_van.danh_gia.diem)
            self._on_diem_doi(str(phong_van.danh_gia.diem))
            self.bien_ket_qua.set(phong_van.danh_gia.result)
            dat_van_ban(self.binh_luan_van_ban, phong_van.danh_gia.binh_luan)
            self.danh_gia_trang_thai.configure(text=f"Đã đánh giá bởi {phong_van.danh_gia.nguoi_danh_gia}")
        else:
            self.diem_bien.set(7.0)
            self._on_diem_doi("7")
            self.bien_ket_qua.set(RESULT_PASS)
            dat_van_ban(self.binh_luan_van_ban, "")
            self.danh_gia_trang_thai.configure(text="Chưa có đánh giá")

    def _dat_danh_gia_state(self, da_bat: bool) -> None:
        state = "normal" if da_bat else "disabled"
        for widget in (self.diem_scale, self.binh_luan_van_ban):
            try:
                widget.configure(state=state)
            except tk.TclError:
                pass

    def _on_diem_doi(self, _gia_tri=None) -> None:
        diem = round(self.diem_bien.get() * 2) / 2
        self.diem_nhan.configure(text=f"{diem:g}/10")

    # ------------------------------------------------------------------
    def _form_when(self):
        ngay_gia_tri = self.ngay_truong.lay_ngay()
        if ngay_gia_tri is None:
            raise LoiKiemTra("Vui lòng chọn ngày phỏng vấn.")
        gio = doc_so_nguyen(self.gio_spin.get() or "0", "Giờ", 0, 23)
        mot_phut = doc_so_nguyen(self.phut_spin.get() or "0", "Phút", 0, 59)
        return combine(ngay_gia_tri, gio, mot_phut)

    def _lich(self) -> None:
        label = self.ho_so_truong.get()
        ho_so_id = self._ho_so_cac_tuy_chon.get(label, "")
        if not ho_so_id:
            showinfo(self, "Vui lòng chọn hồ sơ ứng tuyển cần đặt lịch.")
            return
        try:
            when = self._form_when()
            online = self.loai_bien.get() == INTERVIEW_TYPE_ONLINE
            phong_van = self.ngu_can.cac_phong_van.lich(
                ho_so_id=ho_so_id,
                ten_vong=self._vong_cua_ho_so.get(ho_so_id, ""),
                when=when,
                kind=INTERVIEW_TYPE_ONLINE if online else INTERVIEW_TYPE_OFFLINE,
                link_hop=self.truong_dia_diem.get() if online else "",
                phong=self.truong_phong.get() if not online else "",
                dia_chi=self.truong_dia_chi.get() if not online else "",
                ghi_chu=self.ghi_chu_truong.get(),
            )
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không đặt được lịch")
            return

        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(
            self,
            f"Đã đặt lịch {phong_van.id} lúc {thoi_gian_sang_chuoi(phong_van.when)}.\n"
            f"Địa điểm: {phong_van.dia_diem_thong_tin()}",
        )

    def _reschedule(self) -> None:
        phong_van = self._da_chon_phong_van()
        if phong_van is None:
            showinfo(self, "Vui lòng chọn một lịch phỏng vấn trong bảng để dời lịch.")
            return
        try:
            when = self._form_when()
            self.ngu_can.cac_phong_van.reschedule(phong_van.id, when)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không dời được lịch")
            return
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(self, f"Đã dời lịch {phong_van.id} sang {thoi_gian_sang_chuoi(when)}.")

    def _huy(self) -> None:
        phong_van = self._da_chon_phong_van()
        if phong_van is None:
            showinfo(self, "Vui lòng chọn một lịch phỏng vấn trong bảng để hủy.")
            return
        if not xac_nhan(self, f"Hủy lịch {phong_van.id} của {phong_van.nguoi_phong_van}?"):
            return
        try:
            self.ngu_can.cac_phong_van.huy(phong_van.id)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không hủy được lịch")
            return
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(self, f"Đã hủy lịch {phong_van.id}.")

    def _luu_danh_gia(self) -> None:
        phong_van = self._da_chon_phong_van()
        if phong_van is None:
            showinfo(self, "Vui lòng chọn một buổi phỏng vấn trong bảng để nhập đánh giá.")
            return
        binh_luan = self.binh_luan_van_ban.get("1.0", "end").strip()
        try:
            self.ngu_can.cac_phong_van.luu_danh_gia(
                phong_van.id,
                round(self.diem_bien.get() * 2) / 2,
                binh_luan,
                self.bien_ket_qua.get(),
            )
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không lưu được đánh giá")
            return

        ho_so = self.ngu_can.cac_ho_so.tim(phong_van.ho_so_id)
        thong_bao = f"Đã lưu đánh giá cho {phong_van.id}."
        if ho_so is not None:
            thong_bao += f"\nHồ sơ {ho_so.id}: {ho_so.giai_doan} – {ho_so.trang_thai}."
            if self.bien_ket_qua.get() == RESULT_PASS:
                thong_bao += "\nNhấn “Chuyển vòng” ở tab Pipeline để chuyển sang vòng tiếp theo."
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(self, thong_bao)

    # ------------------------------------------------------------------
    def _dat_lai_form(self) -> None:
        self.vong_truong.set(TAT_CA_VONG)
        self.ho_so_truong.set("")
        self.nguoi_phong_van_truong.set("")
        self.ngay_truong.dat_ngay(None)
        self.gio_spin.set("09")
        self.phut_spin.set("00")
        self.ghi_chu_truong.set("")
        self.truong_dia_diem.set("")
        self.truong_phong.set("")
        self.truong_dia_chi.set("")
        self.loc_from.dat_ngay(None)
        self.loc_to.dat_ngay(None)
        self.binh_luan_van_ban.delete("1.0", "end")
        self.lam_moi()
