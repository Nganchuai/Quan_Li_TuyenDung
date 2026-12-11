"""Cổng ứng tuyển công khai – người ứng tuyển tự nộp hồ sơ (không cần đăng nhập).

Mở từ:
* ``python apply.py`` (chạy độc lập, giống một trang "tuyển dụng" của công ty);
* nút *Nộp hồ sơ ứng tuyển* ở cửa sổ đăng nhập;
* menu *Công cụ → Cổng ứng tuyển* trong cửa sổ chính (chế độ xem trước).
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, ttk

import cau_hinh
from ui.dung_chung import hien_loi, showinfo
from ui.widgets.o_nhap_co_nhan import (
    ONgayCoNhan,
    ONhapCoNhan,
    tao_van_ban_cuon,
    dat_van_ban,
)
from ui.widgets.bang import BangDuLieu
from utils.ngoai_le import LoiTuyenDung
from utils.kiem_tra_du_lieu import ngay_sang_chuoi

KIEM_TRA_DAT = "✔"
KIEM_TRA_TRUOT = "✖"


class CuaSoUngTuyen(tk.Toplevel):
    """Biểu mẫu nộp hồ sơ: chọn vị trí, khai thông tin liên hệ, gửi duyệt."""

    CAC_COT_VI_TRI = [
        ("title", "Vị trí tuyển dụng", 220),
        ("department", "Phòng ban", 110),
        ("deadline", "Hạn nộp", 95),
    ]

    def __init__(self, master, ngu_can, on_da_nop=None) -> None:
        super().__init__(master)
        self.ngu_can = ngu_can
        self.cong = ngu_can.cong
        self.on_da_nop = on_da_nop
        self._cac_vi_tri = {}

        self.title("Cổng ứng tuyển – " + cau_hinh.TIEU_DE_UNG_DUNG)
        self.geometry("1040x720")
        self.minsize(980, 660)
        self.configure(bg=cau_hinh.MAU_NEN)
        self.protocol("WM_DELETE_WINDOW", self._close)

        self._build()
        self.lam_moi_vi_tri()
        self._danh_gia()

        self.bind("<Escape>", lambda _su_kien: self._close())
        self.bind("<Control-Return>", lambda _su_kien: self._nop())
        self.after(150, self.name.focus)

    # ------------------------------------------------------------------
    # Giao diện
    # ------------------------------------------------------------------
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        tieu_de_cot = ttk.Frame(self, style="Header.TFrame", padding=(18, 12))
        tieu_de_cot.grid(row=0, column=0, sticky="ew")
        ttk.Label(tieu_de_cot, text="Cổng ứng tuyển", style="HeaderTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            tieu_de_cot,
            text=(
                "Chọn vị trí đang tuyển và điền đầy đủ thông tin liên hệ. "
                "Hồ sơ hợp lệ sẽ được chuyển ngay tới bộ phận tuyển dụng."
            ),
            style="Header.TLabel",
            justify="left",
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        phan_than = ttk.Frame(self, padding=(12, 10, 12, 4))
        phan_than.grid(row=1, column=0, sticky="nsew")
        phan_than.columnconfigure(0, weight=2)
        phan_than.columnconfigure(1, weight=3)
        phan_than.rowconfigure(0, weight=1)

        self._build_cac_vi_tri(phan_than)
        self._build_form(phan_than)

        chan_trang = ttk.Frame(self, padding=(12, 0, 12, 10))
        chan_trang.grid(row=2, column=0, sticky="ew")
        chan_trang.columnconfigure(0, weight=1)
        self.nhan_trang_thai = ttk.Label(
            chan_trang, text="", style="Hint.TLabel", wraplength=620, justify="left"
        )
        self.nhan_trang_thai.grid(row=0, column=0, sticky="w")
        ttk.Button(chan_trang, text="Đóng", command=self._close).grid(
            row=0, column=1, padx=(8, 6)
        )
        self.nop_nut = ttk.Button(
            chan_trang, text="Gửi hồ sơ ứng tuyển", style="Accent.TButton", command=self._nop
        )
        self.nop_nut.grid(row=0, column=2)

    def _build_cac_vi_tri(self, phan_than) -> None:
        left = ttk.Frame(phan_than)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.columnconfigure(0, weight=1)
        left.rowconfigure(2, weight=1)

        ttk.Label(left, text="1. Chọn vị trí tuyển dụng", style="Section.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )
        self.bang_vi_tri = BangDuLieu(
            left, self.CAC_COT_VI_TRI, height=8
        )
        self.bang_vi_tri.grid(row=1, column=0, sticky="ew")
        self.bang_vi_tri.gan_chon(lambda _su_kien: self._on_vi_tri_da_chon())

        ttk.Label(left, text="Thông tin vị trí", style="Section.TLabel").grid(
            row=2, column=0, sticky="nw", pady=(10, 4)
        )
        self.khung_chi_tiet, self.chi_tiet_van_ban = tao_van_ban_cuon(
            left, height=14, width=44, chi_doc=True
        )
        self.khung_chi_tiet.grid(row=3, column=0, sticky="nsew")
        left.rowconfigure(3, weight=1)

    def _build_form(self, phan_than) -> None:
        right = ttk.Frame(phan_than)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(7, weight=1)

        ttk.Label(right, text="2. Thông tin ứng viên", style="Section.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )

        cac_truong = ttk.Frame(right)
        cac_truong.grid(row=1, column=0, sticky="ew")
        cac_truong.columnconfigure(0, weight=1)

        self.name = ONhapCoNhan(cac_truong, "Họ và tên", bat_buoc=True)
        self.name.grid(row=0, column=0, sticky="ew", pady=(0, 2))

        self.email = ONhapCoNhan(cac_truong, "Email liên hệ", bat_buoc=True)
        self.email.grid(row=1, column=0, sticky="ew", pady=(0, 2))

        self.dien_thoai = ONhapCoNhan(cac_truong, "Số điện thoại", bat_buoc=True)
        self.dien_thoai.grid(row=2, column=0, sticky="ew", pady=(0, 2))

        row = ttk.Frame(cac_truong)
        row.grid(row=3, column=0, sticky="ew")
        row.columnconfigure(0, weight=1)
        row.columnconfigure(1, weight=1)
        self.sinh = ONgayCoNhan(row, "Ngày sinh", bat_buoc=True)
        self.sinh.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.cac_ky_nang = ONhapCoNhan(row, "Kỹ năng (cách nhau bằng dấu phẩy)", bat_buoc=True)
        self.cac_ky_nang.grid(row=0, column=1, sticky="ew")

        ttk.Label(right, text="Giới thiệu bản thân / kinh nghiệm (không bắt buộc)").grid(
            row=2, column=0, sticky="w", pady=(6, 2)
        )
        self.ghi_chu_khung, self.ghi_chu_van_ban = tao_van_ban_cuon(right, height=4, width=52)
        self.ghi_chu_khung.grid(row=3, column=0, sticky="nsew")

        cv_dong = ttk.Frame(right)
        cv_dong.grid(row=4, column=0, sticky="ew", pady=(4, 0))
        cv_dong.columnconfigure(0, weight=1)
        self.cv = ONhapCoNhan(cv_dong, "CV đính kèm (PDF/Word, tối đa 5 MB, không bắt buộc)")
        self.cv.grid(row=0, column=0, sticky="ew")
        ttk.Button(cv_dong, text="Chọn tệp…", command=self._chon_cv).grid(
            row=0, column=1, sticky="s", padx=(6, 0)
        )

        self.bien_dong_y = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            right,
            text="Tôi xác nhận các thông tin trên là đúng sự thật và đồng ý để công ty liên hệ.",
            variable=self.bien_dong_y,
            command=self._danh_gia,
        ).grid(row=5, column=0, sticky="w", pady=(6, 2))

        danh_sach_kiem_tra = ttk.LabelFrame(right, text="Điều kiện xét duyệt", padding=8)
        danh_sach_kiem_tra.grid(row=6, column=0, sticky="ew", pady=(4, 0))
        danh_sach_kiem_tra.columnconfigure(0, weight=1)
        danh_sach_kiem_tra.columnconfigure(1, weight=1)
        self._danh_sach_kiem_tra_khung = danh_sach_kiem_tra
        self._kiem_tra_cac_nhan: dict[str, ttk.Label] = {}
        self._kiem_tra_texts: dict[str, str] = {}

        for bien in (self.name.bien, self.email.bien, self.dien_thoai.bien, self.cac_ky_nang.bien):
            bien.trace_add("write", lambda *_args: self._danh_gia())
        self.sinh.widget.bind("<KeyRelease>", lambda _su_kien: self._danh_gia())
        try:
            self.sinh.widget.bind("<<DateEntrySelected>>", lambda _su_kien: self._danh_gia())
        except tk.TclError:  # pragma: no cover - fallback Entry không có sự kiện này
            pass
        self.ghi_chu_van_ban.bind("<KeyRelease>", lambda _su_kien: self._danh_gia())
        self.cv.bien.trace_add("write", lambda *_args: self._danh_gia())

    # ------------------------------------------------------------------
    # Dữ liệu & kiểm tra
    # ------------------------------------------------------------------
    def _da_chon_vi_tri_id(self) -> str:
        gia_tri = self.bang_vi_tri.iid_da_chon()
        return gia_tri or ""

    def _on_vi_tri_da_chon(self) -> None:
        vi_tri = self.ngu_can.cac_vi_tri.tim(self._da_chon_vi_tri_id()) if self._da_chon_vi_tri_id() else None
        dat_van_ban(self.chi_tiet_van_ban, self.cong.vi_tri_chi_tiet(vi_tri), chi_doc=True)
        self._danh_gia()

    def _sinh_ngay(self):
        try:
            return self.sinh.lay_ngay()
        except LoiTuyenDung:
            return None

    def _cac_ky_nang(self) -> list[str]:
        raw = self.cac_ky_nang.get()
        return [muc.strip() for muc in raw.split(",") if muc.strip()]

    def _hien_tai_du_lieu(self) -> dict:
        return {
            "position_id": self._da_chon_vi_tri_id(),
            "full_name": self.name.get(),
            "email": self.email.get(),
            "phone": self.dien_thoai.get(),
            "birth_date": self._sinh_ngay(),
            "skills": self._cac_ky_nang(),
            "note": self.ghi_chu_van_ban.get("1.0", "end").strip(),
            "cv_path": self.cv.get(),
        }

    def _danh_gia(self) -> None:
        checks = self.cong.dieukien(self._hien_tai_du_lieu())
        ok_dem = 0
        for index, muc in enumerate(checks):
            label = self._kiem_tra_cac_nhan.get(muc["key"])
            if label is None:
                label = ttk.Label(self._danh_sach_kiem_tra_khung, text="", style="Hint.TLabel")
                row, column = divmod(index, 2)
                label.grid(row=row, column=column, sticky="w", padx=(0, 10), pady=1)
                self._kiem_tra_cac_nhan[muc["key"]] = label
            label.configure(
                text=f"{KIEM_TRA_DAT if muc['ok'] else KIEM_TRA_TRUOT} {muc['label']}",
                foreground=cau_hinh.MAU_THANH_CONG if muc["ok"] else cau_hinh.MAU_NGUY_HIEM,
            )
            ok_dem += 1 if muc["ok"] else 0

        da_duyet = ok_dem == len(checks) and self.bien_dong_y.get()
        self.nop_nut.configure(state="normal" if da_duyet else "disabled")
        if not self._cac_vi_tri:
            thong_bao = "Hiện chưa có vị trí nào đang nhận hồ sơ. Vui lòng quay lại sau."
        elif da_duyet:
            thong_bao = "Hồ sơ đã đủ điều kiện. Bấm “Gửi hồ sơ ứng tuyển” để hoàn tất."
        else:
            missing = [
                muc["label"] for muc in checks if not muc["ok"]
            ]
            if missing:
                thong_bao = f"Còn thiếu/chưa hợp lệ: {', '.join(missing)}."
            else:
                thong_bao = "Đánh dấu xác nhận thông tin để bật nút gửi hồ sơ."
        self.nhan_trang_thai.configure(text=thong_bao)

    # ------------------------------------------------------------------
    # Dữ liệu vị trí
    # ------------------------------------------------------------------
    def lam_moi_vi_tri(self) -> None:
        da_chon = self.bang_vi_tri.iid_da_chon()
        self.bang_vi_tri.clear()
        self._cac_vi_tri = {}
        for vi_tri in self.cong.mo_vi_tri():
            self._cac_vi_tri[vi_tri.id] = vi_tri
            self.bang_vi_tri.insert(
                (
                    vi_tri.title,
                    vi_tri.phong_ban,
                    ngay_sang_chuoi(vi_tri.han_chot) if vi_tri.han_chot else "Không giới hạn",
                ),
                iid=vi_tri.id,
            )
        if da_chon and da_chon in self._cac_vi_tri:
            self.bang_vi_tri.cay.selection_set(da_chon)
        elif self._cac_vi_tri:
            dau_tien = next(iter(self._cac_vi_tri))
            self.bang_vi_tri.cay.selection_set(dau_tien)
        self._on_vi_tri_da_chon()

    # ------------------------------------------------------------------
    # Hành động
    # ------------------------------------------------------------------
    def _chon_cv(self) -> None:
        path = filedialog.askopenfilename(
            parent=self,
            title="Chọn tệp CV",
            filetypes=[
                ("Hồ sơ ứng tuyển", "*.pdf *.doc *.docx"),
                ("Tất cả tệp", "*.*"),
            ],
        )
        if path:
            self.cv.set(path)

    def _nop(self) -> None:
        du_lieu = self._hien_tai_du_lieu()
        try:
            _ung_vien, ho_so = self.cong.nop(
                du_lieu, dong_y=self.bien_dong_y.get()
            )
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Chưa gửi được hồ sơ")
            return

        showinfo(self, self.cong.dong_tom_tat(ho_so), "Gửi hồ sơ thành công")
        self._dat_lai_form()
        if callable(self.on_da_nop):
            self.on_da_nop()

    def _dat_lai_form(self) -> None:
        self.name.set("")
        self.email.set("")
        self.dien_thoai.set("")
        self.sinh.dat_ngay(None)
        self.cac_ky_nang.set("")
        self.cv.set("")
        self.ghi_chu_van_ban.delete("1.0", "end")
        self.bien_dong_y.set(False)
        self.lam_moi_vi_tri()
        self._danh_gia()
        self.name.focus()

    def _close(self) -> None:
        self.destroy()
