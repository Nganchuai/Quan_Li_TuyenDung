"""Tab **Pipeline** – Treeview nhóm ứng viên theo giai đoạn (F04)."""

from __future__ import annotations

import hashlib
import tkinter as tk
from tkinter import simpledialog, ttk

import cau_hinh
from ui.dung_chung import mo_cv, xac_nhan, hien_loi, showinfo
from ui.widgets.o_nhap_co_nhan import tao_van_ban_cuon, dat_van_ban
from ui.widgets.bang import BangDuLieu
from utils.ngoai_le import LoiTuyenDung
from utils.kiem_tra_du_lieu import ngay_sang_chuoi, chuan_hoa_van_ban

TAT_CA_VI_TRI = "Tất cả vị trí"

# Danh sách màu sắc cho Avatar (chọn theo hash tên)
CAC_MAU_ANH_DAI_DIEN = [
    "#1F4E79", "#2E7D32", "#D32F2F", "#E65100", "#6A1B9A",
    "#00838F", "#4527A0", "#C2185B", "#00695C", "#283593",
]

# Màu sắc Badge theo từng giai đoạn (màu nền, màu chữ)
STAGE_COLORS = {
    "Ứng tuyển": ("#E3F2FD", "#1565C0"),
    "Sàng lọc hồ sơ": ("#E8F5E9", "#2E7D32"),
    "Phỏng vấn vòng 1": ("#FFF3E0", "#E65100"),
    "Phỏng vấn vòng 2": ("#F3E5F5", "#7B1FA2"),
    "Offer": ("#EDE7F6", "#512DA8"),
    "Đã tuyển": ("#C8E6C9", "#1B5E20"),
    "Bị loại": ("#FFCDD2", "#B71C1C"),
    "Rút hồ sơ": ("#ECEFF1", "#546E7A"),
}

FONT_THE_TEN = ("Segoe UI", 11, "bold")
FONT_THE_BOLD = ("Segoe UI", 10, "bold")
FONT_THE_CO_SO = ("Segoe UI", 10)
FONT_THE_SMALL = ("Segoe UI", 9)
FONT_THE_TINY = ("Segoe UI", 8)
FONT_THE_NHAN_HIEU = ("Segoe UI", 8, "bold")

MAU_CHINH = "#1F4E79"
MAU_VIEN = "#D0D7DE"
MAU_VIEN_DI_CHUOT = "#2E75B6"
MAU_BG_DI_CHUOT = "#F8FAFC"
MAU_BG_DA_CHON = "#EFF6FF"


class TheUngVienTienTrinh(tk.Frame):
    """Khung thông tin ứng viên chuyên biệt cho tab Pipeline (avatar tròn + badge + thông tin hồ sơ)."""

    def __init__(
        self,
        master,
        ung_vien=None,
        ho_so=None,
        vi_tri_tieu_de: str = "",
        on_click=None,
        on_double_click=None,
        width: int = 340,
        height: int = 150,
        **kwargs,
    ):
        super().__init__(
            master,
            relief="solid",
            bd=1,
            bg="white",
            highlightthickness=2,
            highlightbackground=MAU_VIEN,
            highlightcolor=MAU_CHINH,
            padx=12,
            pady=9,
            width=width,
            height=height,
            **kwargs,
        )
        self.pack_propagate(False)
        self._ung_vien = ung_vien
        self._ho_so = ho_so
        self._vi_tri_tieu_de = vi_tri_tieu_de
        self._on_click = on_click
        self._on_double_click = on_double_click
        self._is_da_chon = False
        self._hien_tai_bg = "white"

        self._build_ui()
        if ung_vien:
            self.dat_du_lieu(ung_vien, ho_so, vi_tri_tieu_de)
        else:
            self.dat_du_lieu(None)

        self._bind_cac_su_kien(self)

    def _build_ui(self):
        # Hàng trên: Avatar Canvas tròn + Cột thông tin tên & vị trí + Badge giai đoạn bên phải
        self._tren_khung = tk.Frame(self, bg="white")
        self._tren_khung.pack(fill="x", anchor="n")

        # Avatar Canvas tròn (42x42)
        self._avatar_canvas = tk.Canvas(
            self._tren_khung, width=42, height=42, bg="white", highlightthickness=0
        )
        self._avatar_canvas.pack(side="left", padx=(0, 10))

        # Cột thông tin tên & vị trí
        self._thong_tin_khung = tk.Frame(self._tren_khung, bg="white")
        self._thong_tin_khung.pack(side="left", fill="x", expand=True)

        self._lbl_ten = tk.Label(
            self._thong_tin_khung, text="", font=FONT_THE_TEN, bg="white", fg="#24292F", anchor="w"
        )
        self._lbl_ten.pack(fill="x")

        self._lbl_pos = tk.Label(
            self._thong_tin_khung, text="", font=FONT_THE_SMALL, bg="white", fg="#57606A", anchor="w"
        )
        self._lbl_pos.pack(fill="x")

        # Badge giai đoạn ở góc phải
        self._lbl_nhan_hieu = tk.Label(
            self._tren_khung,
            text="",
            font=FONT_THE_NHAN_HIEU,
            padx=8,
            pady=2,
            relief="flat",
        )
        self._lbl_nhan_hieu.pack(side="right", anchor="ne", padx=(4, 0))

        # Hàng giữa 1: Thông tin liên hệ (Email, SĐT, Nguồn)
        self._lien_he_khung = tk.Frame(self, bg="white")
        self._lien_he_khung.pack(fill="x", pady=(5, 1))

        self._lbl_lien_he = tk.Label(
            self._lien_he_khung,
            text="",
            font=FONT_THE_SMALL,
            bg="white",
            fg="#57606A",
            anchor="w",
        )
        self._lbl_lien_he.pack(fill="x")

        # Hàng giữa 2: Metadata hồ sơ ứng tuyển (Mã hồ sơ, Ngày nộp, Kết quả vòng)
        self._meta_khung = tk.Frame(self, bg="white")
        self._meta_khung.pack(fill="x", pady=(0, 3))

        self._lbl_meta = tk.Label(
            self._meta_khung,
            text="",
            font=FONT_THE_TINY,
            bg="white",
            fg="#57606A",
            anchor="w",
        )
        self._lbl_meta.pack(fill="x")

        # Hàng dưới: Tags kỹ năng
        self._cac_ky_nang_khung = tk.Frame(self, bg="white")
        self._cac_ky_nang_khung.pack(fill="x", anchor="w")

    def _bind_cac_su_kien(self, widget):
        """Gắn sự kiện chuột đệ quy cho toàn bộ widget con."""
        widget.bind("<Enter>", self._on_enter, add="+")
        widget.bind("<Leave>", self._on_leave, add="+")
        widget.bind("<Button-1>", self._handle_click, add="+")
        widget.bind("<Double-Button-1>", self._handle_double_click, add="+")

        for child in widget.winfo_children():
            self._bind_cac_su_kien(child)

    def _on_enter(self, _su_kien=None):
        if not self._is_da_chon:
            self.configure(highlightbackground=MAU_VIEN_DI_CHUOT)
            self._dat_nen_mau(MAU_BG_DI_CHUOT)

    def _on_leave(self, _su_kien=None):
        if not self._is_da_chon:
            self.configure(highlightbackground=MAU_VIEN)
            self._dat_nen_mau("white")

    def _dat_nen_mau(self, color: str):
        self._hien_tai_bg = color
        self.configure(bg=color)
        self._tren_khung.configure(bg=color)
        self._avatar_canvas.configure(bg=color)
        self._thong_tin_khung.configure(bg=color)
        self._lbl_ten.configure(bg=color)
        self._lbl_pos.configure(bg=color)
        self._lien_he_khung.configure(bg=color)
        self._lbl_lien_he.configure(bg=color)
        self._meta_khung.configure(bg=color)
        self._lbl_meta.configure(bg=color)
        self._cac_ky_nang_khung.configure(bg=color)

    def _handle_click(self, _su_kien=None):
        self.dat_da_chon(True)
        if self._on_click and self._ung_vien:
            try:
                self._on_click(self._ung_vien)
            except TypeError:
                self._on_click(getattr(self._ung_vien, "id", ""))

    def _handle_double_click(self, _su_kien=None):
        if self._on_double_click and self._ung_vien:
            try:
                self._on_double_click(self._ung_vien)
            except TypeError:
                self._on_double_click(getattr(self._ung_vien, "id", ""))

    def dat_da_chon(self, da_chon: bool):
        """Đổi viền và nền khi thẻ được chọn."""
        self._is_da_chon = da_chon
        if da_chon:
            self.configure(highlightbackground=MAU_CHINH, highlightthickness=2)
            self._dat_nen_mau(MAU_BG_DA_CHON)
        else:
            self.configure(highlightbackground=MAU_VIEN, highlightthickness=2)
            self._dat_nen_mau("white")

    @property
    def ung_vien(self):
        return self._ung_vien

    @property
    def ho_so(self):
        return self._ho_so

    @property
    def da_chon(self) -> bool:
        return self._is_da_chon

    def dat_du_lieu(self, ung_vien, ho_so=None, vi_tri_tieu_de: str = ""):
        """Cập nhật dữ liệu ứng viên và hồ sơ lên thẻ."""
        self._ung_vien = ung_vien
        self._ho_so = ho_so
        self._vi_tri_tieu_de = vi_tri_tieu_de

        if not ung_vien:
            self._avatar_canvas.delete("all")
            self._avatar_canvas.create_oval(2, 2, 40, 40, fill="#E2E8F0", outline="")
            self._avatar_canvas.create_text(
                21, 21, text="?", fill="#94A3B8", font=("Segoe UI", 12, "bold")
            )
            self._lbl_ten.config(text="(Chưa chọn ứng viên)", fg="#94A3B8")
            self._lbl_pos.config(text="Chọn hồ sơ từ danh sách bên trái", fg="#94A3B8")
            self._lbl_nhan_hieu.config(text="", bg=self._hien_tai_bg, fg=self._hien_tai_bg)
            self._lbl_lien_he.config(text="")
            self._lbl_meta.config(text="")
            for widget in self._cac_ky_nang_khung.winfo_children():
                widget.destroy()
            return

        # 1. Vẽ avatar tròn (màu nền theo hash tên)
        name = getattr(ung_vien, "ho_ten", "")
        can_id = getattr(ung_vien, "id", "")
        dau_tien_letter = name.strip()[:1].upper() if name else "?"
        mau_idx = int(hashlib.md5(name.encode("utf-8")).hexdigest(), 16) % len(CAC_MAU_ANH_DAI_DIEN)
        nen_anh_dai_dien = CAC_MAU_ANH_DAI_DIEN[mau_idx]

        self._avatar_canvas.delete("all")
        self._avatar_canvas.create_oval(2, 2, 40, 40, fill=nen_anh_dai_dien, outline="")
        self._avatar_canvas.create_text(
            21, 21, text=dau_tien_letter, fill="white", font=("Segoe UI", 12, "bold")
        )

        # 2. Tiêu đề tên và vị trí
        self._lbl_ten.config(text=f"{name} ({can_id})" if can_id else name, fg="#24292F")
        pos_id = getattr(ho_so, "vi_tri_id", "") if ho_so else ""
        pos_hien_thi = vi_tri_tieu_de or (pos_id if pos_id else "Chưa ứng tuyển")
        self._lbl_pos.config(text=f"Vị trí: {pos_hien_thi}", fg="#57606A")

        # 3. Badge giai đoạn / kết quả
        giai_doan_ten = getattr(ho_so, "giai_doan", "Chưa nộp") if ho_so else "Chưa nộp"
        if ho_so:
            if getattr(ho_so, "trang_thai", "") == "Bị loại":
                giai_doan_ten = "Bị loại"
            elif getattr(ho_so, "trang_thai", "") == "Rút hồ sơ":
                giai_doan_ten = "Rút hồ sơ"
            elif getattr(ho_so, "trang_thai", "") == "Đã tuyển":
                giai_doan_ten = "Đã tuyển"

        bg_nhan_hieu, fg_nhan_hieu = STAGE_COLORS.get(giai_doan_ten, ("#F0F3F6", "#24292F"))
        self._lbl_nhan_hieu.config(text=giai_doan_ten, bg=bg_nhan_hieu, fg=fg_nhan_hieu)

        # 4. Thông tin liên hệ
        email = getattr(ung_vien, "email", "—")
        dien_thoai = getattr(ung_vien, "dien_thoai", "—")
        nguon = getattr(ung_vien, "nguon", "Khác")
        self._lbl_lien_he.config(text=f"✉ {email}  |  ☎ {dien_thoai}  |  Nguồn: {nguon}")

        # 5. Metadata hồ sơ ứng tuyển
        if ho_so:
            ung_dung_id = getattr(ho_so, "id", "")
            ung_dung_ngay = ngay_sang_chuoi(getattr(ho_so, "ngay_ung_tuyen", None))
            result = getattr(ho_so, "ket_qua_hien_tai", "Chưa có")
            trang_thai = getattr(ho_so, "trang_thai", "")
            meta_parts = [f"📄 Hồ sơ: {ung_dung_id}", f"📅 Ngày nộp: {ung_dung_ngay}"]
            if result:
                meta_parts.append(f"Kết quả vòng: {result}")
            if trang_thai and trang_thai != "Đang xử lý":
                meta_parts.append(f"Trạng thái: {trang_thai}")
            self._lbl_meta.config(text="  |  ".join(meta_parts))
        else:
            self._lbl_meta.config(text="")

        # 6. Render danh sách thẻ kỹ năng (Tags)
        for widget in self._cac_ky_nang_khung.winfo_children():
            widget.destroy()

        cac_ky_nang = sorted(list(getattr(ung_vien, "cac_ky_nang", [])))
        visible_cac_ky_nang = cac_ky_nang[:4]
        for sk in visible_cac_ky_nang:
            nhan_the = tk.Label(
                self._cac_ky_nang_khung,
                text=sk,
                font=FONT_THE_TINY,
                bg="#F0F3F6",
                fg="#24292F",
                padx=6,
                pady=1,
                relief="flat",
            )
            nhan_the.pack(side="left", padx=(0, 4))
            self._bind_cac_su_kien(nhan_the)

        # Nếu có trên 4 kỹ năng thì thêm tag +N
        if len(cac_ky_nang) > 4:
            more_the = tk.Label(
                self._cac_ky_nang_khung,
                text=f"+{len(cac_ky_nang) - 4}",
                font=FONT_THE_TINY,
                bg="#E1E4E8",
                fg="#57606A",
                padx=5,
                pady=1,
            )
            more_the.pack(side="left")
            self._bind_cac_su_kien(more_the)
        elif not cac_ky_nang:
            rong_the = tk.Label(
                self._cac_ky_nang_khung,
                text="Chưa cập nhật kỹ năng",
                font=FONT_THE_TINY,
                bg=self._hien_tai_bg,
                fg="#94A3B8",
            )
            rong_the.pack(side="left")
            self._bind_cac_su_kien(rong_the)


TheUngVien = TheUngVienTienTrinh


class KhungTienTrinh(ttk.Frame):
    """Theo dõi hồ sơ qua từng vòng, chuyển vòng/loại ứng viên."""

    CAC_COT = [
        ("position", "Vị trí", 150),
        ("source", "Nguồn", 90),
        ("date", "Ngày nộp", 85),
        ("result", "Kết quả vòng", 95),
        ("status", "Trạng thái hồ sơ", 110),
    ]

    def __init__(self, master, ung_dung) -> None:
        super().__init__(master, padding=cau_hinh.KHOANG_CACH)
        self.ung_dung = ung_dung
        self.ngu_can = ung_dung.ngu_can
        self._build()
        self.lam_moi()

    # ------------------------------------------------------------------
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        thanh_cong_cu = ttk.Frame(self)
        thanh_cong_cu.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        thanh_cong_cu.columnconfigure(3, weight=1)

        ttk.Label(thanh_cong_cu, text="Vị trí:").grid(row=0, column=0, padx=(0, 4))
        self.bien_vi_tri = tk.StringVar(value=TAT_CA_VI_TRI)
        self.hop_chon_vi_tri = ttk.Combobox(
            thanh_cong_cu, textvariable=self.bien_vi_tri, width=28, state="readonly",
            values=[TAT_CA_VI_TRI],
        )
        self.hop_chon_vi_tri.grid(row=0, column=1)
        self.hop_chon_vi_tri.bind("<<ComboboxSelected>>", lambda _e: self.lam_moi())

        self.hide_ket_thuc_bien = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            thanh_cong_cu, text="Ẩn hồ sơ đã kết thúc", variable=self.hide_ket_thuc_bien,
            command=self.lam_moi,
        ).grid(row=0, column=2, padx=12)

        ttk.Label(thanh_cong_cu, text="Tìm ứng viên:").grid(row=0, column=3, sticky="e", padx=(0, 4))
        self.bien_tim_kiem = tk.StringVar()
        tim_kiem_o_nhap = ttk.Entry(thanh_cong_cu, textvariable=self.bien_tim_kiem, width=22)
        tim_kiem_o_nhap.grid(row=0, column=4)
        tim_kiem_o_nhap.bind("<Return>", lambda _e: self.lam_moi())
        tim_kiem_o_nhap.bind("<Control-f>", lambda _e: tim_kiem_o_nhap.focus_set())

        ttk.Button(thanh_cong_cu, text="Làm mới", command=self.lam_moi).grid(row=0, column=5, padx=(8, 0))

        paned = ttk.Panedwindow(self, orient="horizontal")
        paned.grid(row=1, column=0, sticky="nsew")

        left = ttk.Frame(paned)
        left.columnconfigure(0, weight=1)
        left.rowconfigure(0, weight=1)
        self.bang = BangDuLieu(
            left, self.CAC_COT, height=18, show="tree headings", cay_cot=True
        )
        self.bang.grid(row=0, column=0, sticky="nsew")
        self.bang.tag_configure("stage", background="#EAF2F8", font=cau_hinh.CHU_DAM)
        self.bang.tag_configure("pass", foreground=cau_hinh.MAU_THANH_CONG)
        self.bang.tag_configure("fail", foreground=cau_hinh.MAU_NGUY_HIEM)
        self.bang.tag_configure("pending", foreground=cau_hinh.MAU_NHAT)
        self.bang.gan_chon(lambda _e: self._on_chon())
        self.bang.gan_click_doi(lambda _e: self._hien_chi_tiet())
        paned.add(left, weight=3)

        right = ttk.Frame(paned, padding=(8, 0, 0, 0))
        right.columnconfigure(0, weight=1)
        right.rowconfigure(2, weight=1)
        paned.add(right, weight=2)

        ttk.Label(right, text="Thông tin hồ sơ", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.the_thong_tin = TheUngVienTienTrinh(
            right,
            ung_vien=None,
            width=340,
            on_double_click=lambda _cand: self._hien_chi_tiet(),
        )
        self.the_thong_tin.grid(row=1, column=0, sticky="ew", pady=(4, 6))

        lich_su_box = ttk.LabelFrame(right, text="Lịch sử từng vòng đã qua", padding=6)
        lich_su_box.grid(row=2, column=0, sticky="nsew")
        lich_su_box.columnconfigure(0, weight=1)
        lich_su_box.rowconfigure(0, weight=1)
        self.bang_lich_su = BangDuLieu(
            lich_su_box,
            [
                ("stage", "Giai đoạn", 110),
                ("result", "Kết quả", 80),
                ("date", "Ngày ghi", 85),
            ],
            height=6,
        )
        self.bang_lich_su.grid(row=0, column=0, sticky="nsew")
        self.bang_lich_su.tag_configure("pass", foreground=cau_hinh.MAU_THANH_CONG)
        self.bang_lich_su.tag_configure("fail", foreground=cau_hinh.MAU_NGUY_HIEM)
        self.bang_lich_su.tag_configure("pending", foreground=cau_hinh.MAU_NHAT)

        self.extra_nhan = ttk.Label(right, text="", style="Hint.TLabel", justify="left")
        self.extra_nhan.grid(row=3, column=0, sticky="w", pady=(4, 0))

        cac_nut = ttk.Frame(right)
        cac_nut.grid(row=4, column=0, sticky="ew", pady=(6, 0))
        cac_nut.columnconfigure(0, weight=1)
        cac_nut.columnconfigure(1, weight=1)

        self.nut_tien = ttk.Button(
            cac_nut, text="Chuyển vòng ▶", style="Accent.TButton", command=self._tien
        )
        self.nut_tien.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.tu_choi_nut = ttk.Button(
            cac_nut, text="Loại ứng viên", style="Danger.TButton", command=self._tu_choi
        )
        self.tu_choi_nut.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        self.lich_nut = ttk.Button(
            cac_nut, text="Đặt lịch PV", command=self._lich
        )
        self.lich_nut.grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=(4, 0))
        self.nut_chi_tiet = ttk.Button(cac_nut, text="Xem chi tiết", command=self._hien_chi_tiet)
        self.nut_chi_tiet.grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=(4, 0))

        self.pass_nut = ttk.Button(
            cac_nut, text="Đánh giá Đạt ✔", command=lambda: self._ban_ghi_ket_qua("Đạt")
        )
        self.pass_nut.grid(row=2, column=0, sticky="ew", padx=(0, 4), pady=(4, 0))
        self.nut_that_bai = ttk.Button(
            cac_nut, text="Đánh giá Không đạt ✘", style="Danger.TButton",
            command=lambda: self._ban_ghi_ket_qua("Không đạt"),
        )
        self.nut_that_bai.grid(row=2, column=1, sticky="ew", padx=(4, 0), pady=(4, 0))

        self.reopen_nut = ttk.Button(
            cac_nut, text="Mở lại hồ sơ", command=self._reopen
        )
        self.nut_xoa = ttk.Button(
            cac_nut, text="Xóa hồ sơ", style="Danger.TButton", command=self._xoa
        )
        if self.ngu_can.co_quyen("application.reopen"):
            self.reopen_nut.grid(row=3, column=0, sticky="ew", padx=(0, 4), pady=(4, 0))
            self.nut_xoa.grid(row=3, column=1, sticky="ew", padx=(4, 0), pady=(4, 0))
        elif self.ngu_can.co_quyen("application.delete"):
            self.nut_xoa.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(4, 0))
        ttk.Button(cac_nut, text="📄 Mở CV ứng viên", command=self._mo_cv).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(4, 0)
        )

        self._ung_tuyen_cac_quyen()

    def _ung_tuyen_cac_quyen(self) -> None:
        self.nut_tien.configure(
            state="normal" if self.ngu_can.co_quyen("application.advance") else "disabled"
        )
        self.tu_choi_nut.configure(
            state="normal" if self.ngu_can.co_quyen("application.reject") else "disabled"
        )
        self.lich_nut.configure(
            state="normal" if self.ngu_can.co_quyen("interview.manage") else "disabled"
        )
        co_the_danh_gia = "normal" if self.ngu_can.co_quyen("evaluation.manage") else "disabled"
        self.pass_nut.configure(state=co_the_danh_gia)
        self.nut_that_bai.configure(state=co_the_danh_gia)

    def on_hien(self) -> None:
        self.lam_moi()

    # ------------------------------------------------------------------
    def _vi_tri_cac_tuy_chon(self) -> list[str]:
        return [
            f"{vi_tri.id} – {vi_tri.title}"
            for vi_tri in sorted(self.ngu_can.cac_vi_tri.items, key=lambda muc: muc.id)
        ]

    def _vi_tri_id(self) -> str:
        gia_tri = self.bien_vi_tri.get()
        if gia_tri == TAT_CA_VI_TRI or "–" not in gia_tri:
            return ""
        return gia_tri.split("–", 1)[0].strip()

    # ------------------------------------------------------------------
    def lam_moi(self) -> None:
        self.hop_chon_vi_tri.configure(values=[TAT_CA_VI_TRI, *self._vi_tri_cac_tuy_chon()])
        da_chon = self.bang.iid_da_chon()
        self.bang.clear()

        vi_tri_id = self._vi_tri_id()
        an_da_ket_thuc = self.hide_ket_thuc_bien.get()
        tu_khoa = chuan_hoa_van_ban(self.bien_tim_kiem.get())
        groups = self.ngu_can.cac_ho_so.nhom_giai_doan(vi_tri_id, an_da_ket_thuc)

        tong = 0
        for giai_doan, cac_ho_so in groups:
            visible = []
            for ho_so in cac_ho_so:
                ung_vien = self.ngu_can.cac_ung_vien.tim(ho_so.ung_vien_id)
                if tu_khoa:
                    haystack = chuan_hoa_van_ban(
                        f"{ung_vien.ho_ten if ung_vien else ''} "
                        f"{ung_vien.email if ung_vien else ''} {ho_so.id}"
                    )
                    if tu_khoa not in haystack:
                        continue
                visible.append((ho_so, ung_vien))

            cha_id = f"stage::{giai_doan}"
            self.bang.cay.insert(
                "", "end", iid=cha_id, text=f"{giai_doan} ({len(visible)})",
                open=True, tags=("stage",),
            )
            tong += len(visible)
            for ho_so, ung_vien in visible:
                vi_tri = self.ngu_can.cac_vi_tri.tim(ho_so.vi_tri_id)
                result = ho_so.ket_qua_hien_tai
                ket_qua_the = (
                    "pass" if result == "Đạt" else "fail" if result == "Không đạt" else "pending"
                )
                self.bang.cay.insert(
                    cha_id, "end", iid=ho_so.id,
                    text=ung_vien.ho_ten if ung_vien else ho_so.ung_vien_id,
                    values=(
                        vi_tri.title if vi_tri else ho_so.vi_tri_id,
                        ung_vien.nguon if ung_vien else "—",
                        ngay_sang_chuoi(ho_so.ngay_ung_tuyen),
                        result,
                        ho_so.trang_thai,
                    ),
                    tags=(ket_qua_the,),
                )

        if da_chon and self.bang.cay.exists(da_chon):
            self.bang.cay.selection_set(da_chon)
            self.bang.cay.see(da_chon)
        self._on_chon()
        if tong == 0:
            buoc = "Không có hồ sơ phù hợp bộ lọc." if (tu_khoa or vi_tri_id) else "Chưa có hồ sơ ứng tuyển."
            self.extra_nhan.configure(text=buoc)

    # ------------------------------------------------------------------
    def _da_chon_ho_so(self):
        iid = self.bang.iid_da_chon()
        if not iid or iid.startswith("stage::"):
            return None
        return self.ngu_can.cac_ho_so.tim(iid)

    def _on_chon(self) -> None:
        ho_so = self._da_chon_ho_so()
        if ho_so is None:
            self.the_thong_tin.dat_du_lieu(None)
            self._fill_lich_su(None)
            self.extra_nhan.configure(text="Chọn một ứng viên trong cây để xem chi tiết.")
            return

        ung_vien = self.ngu_can.cac_ung_vien.tim(ho_so.ung_vien_id)
        vi_tri = self.ngu_can.cac_vi_tri.tim(ho_so.vi_tri_id)
        pos_tieu_de = vi_tri.title if vi_tri else (ho_so.vi_tri_id if ho_so else "")
        self.the_thong_tin.dat_du_lieu(ung_vien, ho_so, vi_tri_tieu_de=pos_tieu_de)

        cac_phong_van = self.ngu_can.cac_phong_van.theo_ho_so(ho_so.id)
        sap_toi = [muc for muc in cac_phong_van if not muc.la_da_huy]
        if sap_toi:
            moi_nhat = sap_toi[0]
            when_str = moi_nhat.when.strftime("%d/%m/%Y %H:%M") if moi_nhat.when else "Chưa xếp giờ"
            iv_van_ban = f"📅 Lịch phỏng vấn: {len(sap_toi)} buổi (Gần nhất: {moi_nhat.ten_vong} lúc {when_str})"
        else:
            iv_van_ban = "📅 Lịch phỏng vấn: Chưa có lịch phỏng vấn"
        self.extra_nhan.configure(text=iv_van_ban)
        self._fill_lich_su(ho_so)

    def _fill_lich_su(self, ho_so) -> None:
        """Đổ lịch sử các vòng vào bảng nhỏ ở cột phải."""
        self.bang_lich_su.clear()
        if ho_so is None:
            return
        for ban_ghi in ho_so.lich_su:
            if ban_ghi.result == "Đạt":
                nhan_the = "pass"
            elif ban_ghi.result == "Không đạt":
                nhan_the = "fail"
            else:
                nhan_the = "pending"
            self.bang_lich_su.insert(
                (ban_ghi.giai_doan, ban_ghi.result, ngay_sang_chuoi(ban_ghi.date)),
                tags=(nhan_the,),
            )

    # ------------------------------------------------------------------
    def _yeu_cau_lua_chon(self):
        ho_so = self._da_chon_ho_so()
        if ho_so is None:
            showinfo(self, "Vui lòng chọn một ứng viên (không phải dòng giai đoạn).")
        return ho_so

    def _tien(self) -> None:
        ho_so = self._yeu_cau_lua_chon()
        if ho_so is None:
            return
        if not xac_nhan(
            self,
            f"Chuyển hồ sơ {ho_so.id} từ “{ho_so.giai_doan}” sang vòng tiếp theo?",
        ):
            return
        try:
            _, new_giai_doan = self.ngu_can.cac_ho_so.tien(ho_so.id)
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(self, f"Đã chuyển hồ sơ {ho_so.id} sang “{new_giai_doan}”.")

    def _tu_choi(self) -> None:
        ho_so = self._yeu_cau_lua_chon()
        if ho_so is None:
            return
        ly_do = simpledialog.askstring(
            "Loại ứng viên",
            f"Lý do loại hồ sơ {ho_so.id} (có thể để trống):",
            parent=self,
        )
        if ly_do is None:
            return
        try:
            self.ngu_can.cac_ho_so.tu_choi(ho_so.id, ly_do)
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(self, f"Đã loại hồ sơ {ho_so.id}.")

    def _ban_ghi_ket_qua(self, result: str) -> None:
        """Ghi nhanh kết quả Đạt / Không đạt cho vòng hiện tại."""
        ho_so = self._yeu_cau_lua_chon()
        if ho_so is None:
            return
        if not xac_nhan(
            self,
            f"Ghi kết quả “{result}” cho vòng “{ho_so.giai_doan}” "
            f"của hồ sơ {ho_so.id}?",
        ):
            return
        try:
            self.ngu_can.cac_ho_so.ghi_ket_qua(ho_so.id, result)
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(self, f"Đã ghi kết quả “{result}” cho hồ sơ {ho_so.id}.")

    def _xoa(self) -> None:
        ho_so = self._yeu_cau_lua_chon()
        if ho_so is None:
            return
        ung_vien = self.ngu_can.cac_ung_vien.tim(ho_so.ung_vien_id)
        ten = ung_vien.ho_ten if ung_vien else ho_so.ung_vien_id
        if not xac_nhan(
            self,
            f"Xóa hồ sơ {ho_so.id} của “{ten}” ({ho_so.trang_thai})?\n"
            "Lịch phỏng vấn của hồ sơ này cũng bị xóa. Thao tác không hoàn tác được.",
        ):
            return
        try:
            self.ngu_can.cac_ho_so.xoa_ho_so(ho_so.id)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không xóa được hồ sơ")
            return
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(self, f"Đã xóa hồ sơ {ho_so.id}.")

    def _mo_cv(self) -> None:
        ho_so = self._yeu_cau_lua_chon()
        if ho_so is not None:
            mo_cv(self, self.ngu_can, self.ngu_can.cac_ung_vien.tim(ho_so.ung_vien_id))

    def _reopen(self) -> None:
        ho_so = self._yeu_cau_lua_chon()
        if ho_so is None:
            return
        if not xac_nhan(self, f"Mở lại hồ sơ {ho_so.id} để tiếp tục xử lý?"):
            return
        try:
            self.ngu_can.cac_ho_so.reopen(ho_so.id)
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return
        self.lam_moi()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(self, f"Đã mở lại hồ sơ {ho_so.id} ở giai đoạn “{ho_so.giai_doan}”.")

    def _lich(self) -> None:
        ho_so = self._yeu_cau_lua_chon()
        if ho_so is None:
            return
        self.ung_dung.mo_lich_cho(ho_so.id)

    def _hien_chi_tiet(self) -> None:
        ho_so = self._da_chon_ho_so()
        if ho_so is None:
            return
        HopThoaiChiTietHoSo(self, self.ngu_can, ho_so.id)


# ----------------------------------------------------------------------
class HopThoaiChiTietHoSo(tk.Toplevel):
    """Cửa sổ chi tiết hồ sơ: thẻ ứng viên + lịch sử + lịch phỏng vấn."""

    def __init__(self, master, ngu_can, ho_so_id: str) -> None:
        super().__init__(master)
        self.ngu_can = ngu_can
        ho_so = ngu_can.cac_ho_so.get(ho_so_id)
        ung_vien = ngu_can.cac_ung_vien.tim(ho_so.ung_vien_id)
        vi_tri = ngu_can.cac_vi_tri.tim(ho_so.vi_tri_id)
        cac_phong_van = ngu_can.cac_phong_van.theo_ho_so(ho_so.id)

        self.title(f"Chi tiết hồ sơ {ho_so.id}")
        self.geometry("620x560")
        self.minsize(560, 480)
        self.configure(bg=cau_hinh.MAU_NEN)

        phan_than = ttk.Frame(self, padding=12)
        phan_than.pack(fill="both", expand=True)
        phan_than.columnconfigure(0, weight=1)
        phan_than.rowconfigure(3, weight=2)
        phan_than.rowconfigure(4, weight=1)

        ttk.Label(
            phan_than,
            text=f"Hồ sơ {ho_so.id} – {ho_so.giai_doan}",
            style="Title.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            phan_than,
            text=(
                f"Vị trí: {vi_tri.title if vi_tri else ho_so.vi_tri_id}  ·  "
                f"Trạng thái: {ho_so.trang_thai}  ·  "
                f"Ngày nộp: {ngay_sang_chuoi(ho_so.ngay_ung_tuyen)}"
            ),
            style="Hint.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(0, 6))

        pos_tieu_de = vi_tri.title if vi_tri else (ho_so.vi_tri_id if ho_so else "")
        the_thong_tin = TheUngVienTienTrinh(
            phan_than,
            ung_vien=ung_vien,
            ho_so=ho_so,
            vi_tri_tieu_de=pos_tieu_de,
            width=560,
        )
        the_thong_tin.grid(row=2, column=0, sticky="new")

        lich_su_box = ttk.LabelFrame(phan_than, text="Lịch sử các vòng", padding=6)
        lich_su_box.grid(row=3, column=0, sticky="nsew", pady=(8, 6))
        lich_su_box.columnconfigure(0, weight=1)
        khung, text = tao_van_ban_cuon(lich_su_box, height=8, width=60, chi_doc=True)
        khung.grid(row=0, column=0, sticky="nsew")
        dat_van_ban(text, ngu_can.cac_ho_so.van_ban_lich_su(ho_so), chi_doc=True)

        phong_van_box = ttk.LabelFrame(phan_than, text="Lịch phỏng vấn & đánh giá", padding=6)
        phong_van_box.grid(row=4, column=0, sticky="nsew")
        phong_van_box.columnconfigure(0, weight=1)
        cac_dong_van_ban = []
        for phong_van in cac_phong_van:
            cac_dong_van_ban.append(
                f"{phong_van.id}  {phong_van.ten_vong}  "
                f"{phong_van.when.strftime('%d/%m/%Y %H:%M') if phong_van.when else '—'}  "
                f"{phong_van.nguoi_phong_van}  [{phong_van.trang_thai}]  {phong_van.dia_diem_thong_tin()}"
            )
            if phong_van.danh_gia:
                cac_dong_van_ban.append(
                    f"    → {phong_van.danh_gia.diem:g}/10 – {phong_van.danh_gia.result}"
                    f" – {phong_van.danh_gia.binh_luan[:80]}"
                )
        frame2, text2 = tao_van_ban_cuon(phong_van_box, height=5, width=60, chi_doc=True)
        frame2.grid(row=0, column=0, sticky="nsew")
        dat_van_ban(text2, "\n".join(cac_dong_van_ban) or "(Chưa có lịch phỏng vấn)", chi_doc=True)

        ttk.Button(phan_than, text="Đóng", command=self.destroy).grid(
            row=5, column=0, sticky="e", pady=(8, 0)
        )
        self.bind("<Escape>", lambda _e: self.destroy())
        self.transient(master)
        self.grab_set()
