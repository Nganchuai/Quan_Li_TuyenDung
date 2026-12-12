"""Tab **Ứng viên** – tiếp nhận hồ sơ và CRUD ứng viên (F02, F03)."""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, ttk

import cau_hinh
from hang_so import SOURCES
from models.ung_vien import UngVien
from ui.dung_chung import mo_cv, xac_nhan, hien_loi, showinfo, showwarning
from ui.widgets.the_ung_vien import TheUngVien
from ui.widgets.o_nhap_co_nhan import (
    HopChonCoNhan,
    ONgayCoNhan,
    ONhapCoNhan,
    tao_van_ban_cuon,
    dat_van_ban,
)
from ui.widgets.bang import BangDuLieu, gan_cuon_chuot, tao_sap_xep
from utils.ngoai_le import LoiTuyenDung, LoiKiemTra, TuChoiQuyen

KHONG_CO_VI_TRI = "— Không ứng tuyển —"
TAT_CA_VI_TRI = "Tất cả"


class KhungUngVien(ttk.Frame):
    """Bảng/thẻ ứng viên bên trái, form tiếp nhận hồ sơ bên phải."""

    CAC_COT = [
        ("id", "Mã", 62),
        ("name", "Họ tên", 150),
        ("email", "Email", 180),
        ("phone", "SĐT", 95),
        ("source", "Nguồn", 95),
        ("position", "Vị trí ứng tuyển", 165),
        ("stage", "Giai đoạn", 120),
    ]

    def __init__(self, master, ung_dung) -> None:
        super().__init__(master, padding=cau_hinh.KHOANG_CACH)
        self.ung_dung = ung_dung
        self.ngu_can = ung_dung.ngu_can
        self._editing_id = ""
        self._the_widgets: list[TheUngVien] = []
        self._dang_xem_the = False
        self._the_can_dung = True
        self._cac_ung_vien_the: list[UngVien] = []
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
        tim_kiem_o_nhap = ttk.Entry(thanh_cong_cu, textvariable=self.bien_tim_kiem, width=24)
        tim_kiem_o_nhap.grid(row=0, column=1, sticky="w")
        tim_kiem_o_nhap.bind("<Return>", lambda _e: self.lam_moi())
        tim_kiem_o_nhap.bind("<Control-f>", lambda _e: tim_kiem_o_nhap.focus_set())

        ttk.Label(thanh_cong_cu, text="Nguồn:").grid(row=0, column=2, padx=(10, 4))
        self.nguon_bien = tk.StringVar(value=TAT_CA_VI_TRI)
        nguon_combo = ttk.Combobox(
            thanh_cong_cu, textvariable=self.nguon_bien, width=14, state="readonly",
            values=[TAT_CA_VI_TRI, *SOURCES],
        )
        nguon_combo.grid(row=0, column=3)
        nguon_combo.bind("<<ComboboxSelected>>", lambda _e: self.lam_moi())

        ttk.Label(thanh_cong_cu, text="Vị trí:").grid(row=0, column=4, padx=(10, 4))
        self.bien_vi_tri = tk.StringVar(value=TAT_CA_VI_TRI)
        self.hop_chon_vi_tri = ttk.Combobox(
            thanh_cong_cu, textvariable=self.bien_vi_tri, width=26, state="readonly",
            values=[TAT_CA_VI_TRI],
        )
        self.hop_chon_vi_tri.grid(row=0, column=5)
        self.hop_chon_vi_tri.bind("<<ComboboxSelected>>", lambda _e: self.lam_moi())

        ttk.Button(thanh_cong_cu, text="Bảng", command=self._hien_bang).grid(row=0, column=6, padx=(10, 2))
        ttk.Button(thanh_cong_cu, text="Thẻ", command=self._hien_cac_the).grid(row=0, column=7, padx=2)
        ttk.Button(thanh_cong_cu, text="Lọc", command=self.lam_moi).grid(row=0, column=8, padx=2)
        ttk.Button(thanh_cong_cu, text="Làm mới", command=self._dat_lai_form).grid(row=0, column=9, padx=2)

        paned = ttk.Panedwindow(self, orient="horizontal")
        paned.grid(row=1, column=0, sticky="nsew")

        left = ttk.Frame(paned)
        left.columnconfigure(0, weight=1)
        left.rowconfigure(0, weight=1)

        self.khung_bang = ttk.Frame(left)
        self.khung_bang.grid(row=0, column=0, sticky="nsew")
        self.khung_bang.columnconfigure(0, weight=1)
        self.khung_bang.rowconfigure(0, weight=1)
        self.bang = BangDuLieu(self.khung_bang, self.CAC_COT, height=18)
        self.bang.grid(row=0, column=0, sticky="nsew")
        tao_sap_xep(self.bang.cay)
        self.bang.gan_chon(lambda _e: self._on_chon())
        self.bang.cay.bind("<Control-f>", lambda _e: tim_kiem_o_nhap.focus_set())

        self.khung_the = ttk.Frame(left)
        self.khung_the.grid(row=0, column=0, sticky="nsew")
        self.khung_the.columnconfigure(0, weight=1)
        self.khung_the.rowconfigure(0, weight=1)
        self._cac_the_canvas = tk.Canvas(
            self.khung_the, bg=cau_hinh.MAU_NEN, highlightthickness=0
        )
        vung_cuon_the = ttk.Scrollbar(
            self.khung_the, orient="vertical", command=self._cac_the_canvas.yview
        )
        self._cac_the_canvas.configure(yscrollcommand=vung_cuon_the.set)
        self._cac_the_canvas.grid(row=0, column=0, sticky="nsew")
        vung_cuon_the.grid(row=0, column=1, sticky="ns")
        self._cac_the_ben_trong = ttk.Frame(self._cac_the_canvas)
        self._cac_the_cua_so = self._cac_the_canvas.create_window(
            (0, 0), window=self._cac_the_ben_trong, anchor="nw"
        )
        self._cac_the_ben_trong.bind(
            "<Configure>",
            lambda _e: self._cac_the_canvas.configure(
                scrollregion=self._cac_the_canvas.bbox("all")
            ),
        )
        self._cac_the_canvas.bind(
            "<Configure>",
            lambda su_kien: self._cac_the_canvas.itemconfigure(
                self._cac_the_cua_so, width=su_kien.width
            ),
        )
        gan_cuon_chuot(self._cac_the_canvas, self._cac_the_canvas)
        self.khung_bang.tkraise()
        paned.add(left, weight=3)

        right = ttk.Frame(paned, padding=(8, 0, 0, 0))
        right.columnconfigure(0, weight=1)
        right.columnconfigure(1, weight=1)
        paned.add(right, weight=2)

        ttk.Label(right, text="Tiếp nhận hồ sơ ứng viên", style="Section.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )

        self.ten_truong = ONhapCoNhan(right, "Họ tên", bat_buoc=True)
        self.ten_truong.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 4))

        self.email_truong = ONhapCoNhan(right, "Email", bat_buoc=True)
        self.email_truong.grid(row=2, column=0, sticky="ew", padx=(0, 4), pady=(0, 4))
        self.dien_thoai_truong = ONhapCoNhan(right, "Số điện thoại", bat_buoc=True)
        self.dien_thoai_truong.grid(row=2, column=1, sticky="ew", padx=(4, 0), pady=(0, 4))

        self.sinh_truong = ONgayCoNhan(right, "Ngày sinh")
        self.sinh_truong.grid(row=3, column=0, sticky="w", padx=(0, 4), pady=(0, 4))
        self.nguon_truong = HopChonCoNhan(right, "Nguồn ứng viên", SOURCES)
        self.nguon_truong.grid(row=3, column=1, sticky="ew", padx=(4, 0), pady=(0, 4))
        self.nguon_truong.set(SOURCES[0])

        self.cac_ky_nang_truong = ONhapCoNhan(right, "Kỹ năng (cách nhau dấu phẩy)")
        self.cac_ky_nang_truong.grid(row=4, column=0, sticky="ew", padx=(0, 4), pady=(0, 4))
        self.truong_vi_tri = HopChonCoNhan(right, "Vị trí ứng tuyển", [KHONG_CO_VI_TRI])
        self.truong_vi_tri.grid(row=4, column=1, sticky="ew", padx=(4, 0), pady=(0, 4))
        self.truong_vi_tri.set(KHONG_CO_VI_TRI)

        khung_cv = ttk.Frame(right)
        khung_cv.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(0, 4))
        khung_cv.columnconfigure(0, weight=1)
        self.cv_truong = ONhapCoNhan(khung_cv, "CV (PDF/Word, tối đa 5 MB) – lưu vào data/cv")
        self.cv_truong.grid(row=0, column=0, sticky="ew")
        ttk.Button(khung_cv, text="Chọn file…", command=self._duyet_cv).grid(
            row=0, column=1, padx=(4, 0), pady=(18, 0)
        )
        ttk.Button(khung_cv, text="Mở CV", command=self._mo_cv).grid(
            row=0, column=2, padx=(4, 0), pady=(18, 0)
        )

        ghi_chu_box = ttk.LabelFrame(right, text="Ghi chú", padding=6)
        ghi_chu_box.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(2, 4))
        ghi_chu_box.columnconfigure(0, weight=1)
        self.ghi_chu_khung, self.ghi_chu_van_ban = tao_van_ban_cuon(ghi_chu_box, height=2, width=30)
        self.ghi_chu_khung.grid(row=0, column=0, sticky="ew")

        self.nhan_thong_bao = ttk.Label(right, text="", style="Success.TLabel")
        self.nhan_thong_bao.grid(row=7, column=0, columnspan=2, sticky="w")

        cac_nut = ttk.Frame(right)
        cac_nut.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(2, 4))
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

        preview_box = ttk.LabelFrame(right, text="Xem trước", padding=6)
        preview_box.grid(row=9, column=0, columnspan=2, sticky="ew")
        self.preview_the = TheUngVien(preview_box, ung_vien=None, width=320)
        self.preview_the.pack(fill="x")

        self._ung_tuyen_cac_quyen()

    # ------------------------------------------------------------------
    def _ung_tuyen_cac_quyen(self) -> None:
        self.nut_them.configure(
            state="normal" if self.ngu_can.co_quyen("candidate.create") else "disabled"
        )
        self.nut_sua.configure(
            state="normal" if self.ngu_can.co_quyen("candidate.edit") else "disabled"
        )
        self.nut_xoa.configure(
            state="normal" if self.ngu_can.co_quyen("candidate.delete") else "disabled"
        )

    def on_hien(self) -> None:
        self.lam_moi()

    # ------------------------------------------------------------------
    def _vi_tri_nhan(self, vi_tri) -> str:
        return f"{vi_tri.id} – {vi_tri.title}"

    def _vi_tri_cac_tuy_chon(self, chi_dang_mo: bool = False) -> list[str]:
        cac_vi_tri = self.ngu_can.cac_vi_tri.mo_vi_tri() if chi_dang_mo else sorted(
            self.ngu_can.cac_vi_tri.items, key=lambda muc: muc.id
        )
        return [self._vi_tri_nhan(vi_tri) for vi_tri in cac_vi_tri]

    def _vi_tri_id_from_nhan(self, label: str) -> str:
        if not label or label in (TAT_CA_VI_TRI, KHONG_CO_VI_TRI):
            return ""
        return label.split("–", 1)[0].strip()

    # ------------------------------------------------------------------
    def lam_moi(self) -> None:
        """Nạp lại bảng/thẻ theo bộ lọc."""
        self.hop_chon_vi_tri.configure(values=[TAT_CA_VI_TRI, *self._vi_tri_cac_tuy_chon()])
        self.truong_vi_tri.dat_cac_gia_tri([KHONG_CO_VI_TRI, *self._vi_tri_cac_tuy_chon(chi_dang_mo=True)])

        vi_tri_id = self._vi_tri_id_from_nhan(self.bien_vi_tri.get())
        cac_ung_vien = self.ngu_can.cac_ung_vien.filter(
            tu_khoa=self.bien_tim_kiem.get(),
            nguon=self.nguon_bien.get(),
            vi_tri_id=vi_tri_id,
        )
        da_chon = self.bang.iid_da_chon()

        self.bang.clear()
        for index, ung_vien in enumerate(cac_ung_vien):
            ho_so = self._chinh_ho_so(ung_vien.id)
            vi_tri_van_ban = "—"
            giai_doan_van_ban = "—"
            if ho_so is not None:
                vi_tri = self.ngu_can.cac_vi_tri.tim(ho_so.vi_tri_id)
                vi_tri_van_ban = vi_tri.title if vi_tri else ho_so.vi_tri_id
                giai_doan_van_ban = ho_so.giai_doan
            self.bang.insert(
                (
                    ung_vien.id,
                    ung_vien.ho_ten,
                    ung_vien.email,
                    ung_vien.dien_thoai,
                    ung_vien.nguon,
                    vi_tri_van_ban,
                    giai_doan_van_ban,
                ),
                iid=ung_vien.id,
                tags=("even" if index % 2 == 0 else "odd",),
            )

        if da_chon and self.bang.cay.exists(da_chon):
            self.bang.cay.selection_set(da_chon)
        self._cac_ung_vien_the = cac_ung_vien
        if self._dang_xem_the:  # dựng thẻ tốn thời gian: chỉ dựng khi đang xem dạng Thẻ
            self._build_cac_the(cac_ung_vien)
        else:
            self._the_can_dung = True
        self._cap_nhat_thong_bao("")

    def _chinh_ho_so(self, ung_vien_id: str):
        cac_ho_so = self.ngu_can.cac_ho_so.theo_ung_vien(ung_vien_id)
        if not cac_ho_so:
            return None
        for ho_so in cac_ho_so:
            if not ho_so.da_ket_thuc:
                return ho_so
        return cac_ho_so[0]

    def _build_cac_the(self, cac_ung_vien: list[UngVien]) -> None:
        for child in self._cac_the_ben_trong.winfo_children():
            child.destroy()
        self._the_widgets = []
        self._the_can_dung = False
        if not cac_ung_vien:
            ttk.Label(
                self._cac_the_ben_trong, text="Không tìm thấy ứng viên nào.",
                style="Hint.TLabel",
            ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
            return

        for index, ung_vien in enumerate(cac_ung_vien):
            ho_so = self._chinh_ho_so(ung_vien.id)
            the_thong_tin = TheUngVien(
                self._cac_the_ben_trong,
                ung_vien=ung_vien,
                ho_so=ho_so,
                on_click=lambda cand: self._chon_ung_vien(cand.id if cand else ""),
                on_double_click=lambda cand: self._chon_ung_vien(cand.id if cand else ""),
                width=330,
            )
            the_thong_tin.grid(
                row=index // 2, column=index % 2, padx=6, pady=6, sticky="nw"
            )
            self._the_widgets.append(the_thong_tin)
        self._cac_the_ben_trong.columnconfigure(0, weight=1)
        self._cac_the_ben_trong.columnconfigure(1, weight=1)

    def _hien_bang(self) -> None:
        self._dang_xem_the = False
        self.khung_bang.tkraise()

    def _hien_cac_the(self) -> None:
        self._dang_xem_the = True
        if self._the_can_dung:
            self._build_cac_the(self._cac_ung_vien_the)
        self.khung_the.tkraise()

    # ------------------------------------------------------------------
    def _on_chon(self) -> None:
        ung_vien_id = self.bang.iid_da_chon()
        self._chon_ung_vien(ung_vien_id, cap_nhat_cay=False)

    def _chon_ung_vien(self, ung_vien_id: str, cap_nhat_cay: bool = True) -> None:
        if not ung_vien_id:
            return
        ung_vien = self.ngu_can.cac_ung_vien.tim(ung_vien_id)
        if ung_vien is None:
            return
        self._editing_id = ung_vien.id
        self.ten_truong.set(ung_vien.ho_ten)
        self.email_truong.set(ung_vien.email)
        self.dien_thoai_truong.set(ung_vien.dien_thoai)
        self.sinh_truong.dat_ngay(ung_vien.ngay_sinh)
        self.nguon_truong.set(ung_vien.nguon)
        self.cac_ky_nang_truong.set(", ".join(sorted(ung_vien.cac_ky_nang)))
        self.cv_truong.set(ung_vien.duong_dan_cv)
        dat_van_ban(self.ghi_chu_van_ban, ung_vien.ghi_chu)

        ho_so = self._chinh_ho_so(ung_vien.id)
        if ho_so is not None:
            label = f"{ho_so.vi_tri_id} – " + (
                self.ngu_can.cac_vi_tri.tim(ho_so.vi_tri_id).title
                if self.ngu_can.cac_vi_tri.tim(ho_so.vi_tri_id)
                else ""
            )
            self.truong_vi_tri.set(label)
        else:
            self.truong_vi_tri.set(KHONG_CO_VI_TRI)

        self.preview_the.dat_du_lieu(ung_vien, ho_so)
        for the_thong_tin in self._the_widgets:
            hien_tai = the_thong_tin.ung_vien
            the_thong_tin.dat_da_chon(hien_tai is not None and hien_tai.id == ung_vien.id)
        if cap_nhat_cay and self.bang.cay.exists(ung_vien.id):
            self.bang.cay.selection_set(ung_vien.id)
            self.bang.cay.see(ung_vien.id)

    def _dat_lai_form(self) -> None:
        self._editing_id = ""
        self.ten_truong.set("")
        self.email_truong.set("")
        self.dien_thoai_truong.set("")
        self.sinh_truong.dat_ngay(None)
        self.nguon_truong.set(SOURCES[0])
        self.cac_ky_nang_truong.set("")
        self.truong_vi_tri.set(KHONG_CO_VI_TRI)
        self.cv_truong.set("")
        dat_van_ban(self.ghi_chu_van_ban, "")
        self.preview_the.dat_du_lieu(None)
        self.bang.cay.selection_remove(self.bang.cay.selection())
        self.ten_truong.focus()
        self._cap_nhat_thong_bao("")

    def _duyet_cv(self) -> None:
        path = filedialog.askopenfilename(
            parent=self,
            title="Chọn file CV",
            filetypes=[("Tài liệu", "*.pdf *.doc *.docx"), ("Tất cả", "*.*")],
        )
        if path:
            self.cv_truong.set(path)

    def _mo_cv(self) -> None:
        ung_vien_id = self.bang.iid_da_chon() or self._editing_id
        mo_cv(self, self.ngu_can, self.ngu_can.cac_ung_vien.tim(ung_vien_id) if ung_vien_id else None)

    # ------------------------------------------------------------------
    def _collect(self) -> UngVien:
        ho_ten = self.ten_truong.get()
        if not ho_ten:
            raise LoiKiemTra("Vui lòng nhập họ tên ứng viên.")
        email = self.email_truong.get()
        if not email:
            raise LoiKiemTra("Vui lòng nhập email ứng viên.")
        dien_thoai = self.dien_thoai_truong.get()
        if not dien_thoai:
            raise LoiKiemTra("Vui lòng nhập số điện thoại ứng viên.")

        cac_ky_nang = [
            muc.strip()
            for muc in self.cac_ky_nang_truong.get().replace(";", ",").split(",")
            if muc.strip()
        ]
        existing = self.ngu_can.cac_ung_vien.tim(self._editing_id) if self._editing_id else None
        ung_vien = existing or UngVien()
        ung_vien.ho_ten = ho_ten
        ung_vien.email = email
        ung_vien.dien_thoai = dien_thoai
        ung_vien.ngay_sinh = self.sinh_truong.lay_ngay()
        ung_vien.nguon = self.nguon_truong.get() or SOURCES[0]
        ung_vien.cac_ky_nang = cac_ky_nang
        ung_vien.duong_dan_cv = self.cv_truong.get()
        ung_vien.ghi_chu = self.ghi_chu_van_ban.get("1.0", "end").strip()
        return ung_vien

    def _add(self) -> None:
        try:
            ung_vien = self._collect()
            ung_vien.kiem_tra_hop_le()
            self.ngu_can.cac_ung_vien.add(ung_vien)
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return

        warning = ""
        vi_tri_id = self._vi_tri_id_from_nhan(self.truong_vi_tri.get())
        if vi_tri_id:
            try:
                self.ngu_can.cac_ho_so.tao_ho_so(ung_vien.id, vi_tri_id)
            except LoiTuyenDung as exc:
                warning = (
                    f"\n\nỨng viên đã được lưu nhưng chưa tạo được hồ sơ ứng tuyển:\n{exc}"
                )

        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        self._chon_ung_vien(ung_vien.id)
        self._cap_nhat_thong_bao(f"Đã thêm ứng viên {ung_vien.id}.")
        if warning:
            showwarning(self, f"Đã thêm ứng viên {ung_vien.id}.{warning}")
        else:
            showinfo(self, f"Đã thêm ứng viên {ung_vien.id} – {ung_vien.ho_ten}.")

    def _cap_nhat(self) -> None:
        if not self._editing_id:
            self._cap_nhat_thong_bao("Hãy chọn một ứng viên để sửa.", error=True)
            return
        try:
            ung_vien = self._collect()
            self.ngu_can.cac_ung_vien.update(ung_vien)
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return

        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        self._chon_ung_vien(ung_vien.id)
        self._cap_nhat_thong_bao(f"Đã cập nhật ứng viên {ung_vien.id}.")

        vi_tri_id = self._vi_tri_id_from_nhan(self.truong_vi_tri.get())
        if vi_tri_id and not self.ngu_can.cac_ho_so.theo_ung_vien(ung_vien.id):
            try:
                self.ngu_can.cac_ho_so.tao_ho_so(ung_vien.id, vi_tri_id)
            except LoiTuyenDung as exc:
                showwarning(self, f"Chưa tạo được hồ sơ ứng tuyển:\n{exc}")

    def _delete(self) -> None:
        ung_vien_id = self.bang.iid_da_chon() or self._editing_id
        if not ung_vien_id:
            self._cap_nhat_thong_bao("Hãy chọn một ứng viên để xóa.", error=True)
            return
        ung_vien = self.ngu_can.cac_ung_vien.tim(ung_vien_id)
        if ung_vien is None:
            return
        if not xac_nhan(self, f"Xóa ứng viên “{ung_vien.ho_ten}” ({ung_vien.id})?"):
            return
        try:
            self.ngu_can.cac_ung_vien.delete(ung_vien.id)
        except TuChoiQuyen as exc:
            hien_loi(self, exc, "Không xóa được ứng viên")
            return
        except LoiTuyenDung as exc:
            if not xac_nhan(self, f"{exc}\n\nXóa kèm toàn bộ hồ sơ và lịch phỏng vấn của ứng viên này?"):
                return
            try:
                self.ngu_can.cac_ung_vien.delete(ung_vien.id, cascade=True)
            except LoiTuyenDung as ben_trong:
                hien_loi(self, ben_trong)
                return
        self._dat_lai_form()
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        self.ung_dung.dat_trang_thai(f"Đã xóa ứng viên {ung_vien_id}")

    # ------------------------------------------------------------------
    def _cap_nhat_thong_bao(self, thong_bao: str, error: bool = False) -> None:
        self.nhan_thong_bao.configure(
            text=thong_bao, style="Danger.TLabel" if error else "Success.TLabel"
        )
        if thong_bao and not error:
            self.ung_dung.dat_trang_thai(thong_bao)
            self.after(4000, lambda: self.nhan_thong_bao.configure(text=""))
