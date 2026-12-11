"""Tab **Quản trị** – tài khoản, sao lưu/khôi phục và nhật ký (F14, F15)."""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import ttk

import cau_hinh
from hang_so import ROLE_LABELS, ROLES
from ui.dung_chung import canh_giua_cua_so, xac_nhan, hien_loi, showinfo, showwarning
from ui.widgets.o_nhap_co_nhan import (
    HopChonCoNhan,
    ONhapCoNhan,
    tao_van_ban_cuon,
    dat_van_ban,
)
from ui.widgets.bang import BangDuLieu, tao_sap_xep
from utils import bao_mat
from utils.ngoai_le import LoiTuyenDung
from utils.nhat_ky import doc_cuoi

VAI_TRO_CAC_LUA_CHON: list[str] = [ROLE_LABELS[vai_tro] for vai_tro in ROLES]


class KhungQuanTri(ttk.Frame):
    """Khu vực dành riêng cho Quản trị viên."""

    CAC_COT_TAI_KHOAN = [
        ("username", "Tên đăng nhập", 130),
        ("full_name", "Họ tên", 190),
        ("role", "Vai trò", 130),
        ("active", "Trạng thái", 96),
        ("must_change", "Mật khẩu tạm", 110),
        ("created_at", "Ngày tạo", 110),
    ]

    CAC_COT_SAO_LUU = [
        ("name", "Tên bản sao lưu", 300),
        ("created_at", "Thời điểm", 150),
        ("size", "Dung lượng", 100),
    ]

    def __init__(self, master, ung_dung) -> None:
        super().__init__(master, padding=cau_hinh.KHOANG_CACH)
        self.ung_dung = ung_dung
        self.ngu_can = ung_dung.ngu_can
        self._sao_luu_paths: dict[str, str] = {}
        self._build()
        self.lam_moi()

    # ------------------------------------------------------------------
    # Dựng giao diện
    # ------------------------------------------------------------------
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        tieu_de_cot = ttk.Frame(self)
        tieu_de_cot.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        tieu_de_cot.columnconfigure(0, weight=1)
        ttk.Label(tieu_de_cot, text="Quản trị hệ thống", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.tom_tat_nhan = ttk.Label(tieu_de_cot, text="", style="Hint.TLabel")
        self.tom_tat_nhan.grid(row=0, column=1, sticky="e")

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky="nsew")
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        self.tab_tai_khoan = ttk.Frame(self.notebook, padding=8)
        self.tab_sao_luu = ttk.Frame(self.notebook, padding=8)
        self.tab_nhat_ky = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(self.tab_tai_khoan, text="  Tài khoản  ")
        self.notebook.add(self.tab_sao_luu, text="  Sao lưu / Khôi phục  ")
        self.notebook.add(self.tab_nhat_ky, text="  Nhật ký hoạt động  ")

        self._build_cac_tai_khoan_tab()
        self._build_sao_luu_tab()
        self._build_nhat_ky_tab()

    # ------------------------------------------------------------------
    def _build_cac_tai_khoan_tab(self) -> None:
        tab = self.tab_tai_khoan
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)

        thanh_cong_cu = ttk.Frame(tab)
        thanh_cong_cu.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        thanh_cong_cu.columnconfigure(1, weight=1)

        ttk.Label(thanh_cong_cu, text="Tìm kiếm:").grid(row=0, column=0, padx=(0, 4))
        self.bien_tim_kiem = tk.StringVar()
        tim_kiem_o_nhap = ttk.Entry(thanh_cong_cu, textvariable=self.bien_tim_kiem, width=24)
        tim_kiem_o_nhap.grid(row=0, column=1, sticky="w")
        tim_kiem_o_nhap.bind("<Return>", lambda _su_kien: self.lam_moi())
        ttk.Button(thanh_cong_cu, text="Lọc", command=self.lam_moi).grid(
            row=0, column=2, padx=(4, 10)
        )

        co_the_quan_li = self.ngu_can.co_quyen("user.manage")
        state = "normal" if co_the_quan_li else "disabled"
        ttk.Button(
            thanh_cong_cu, text="Thêm tài khoản", style="Accent.TButton",
            command=self._add_nguoi_dung, state=state,
        ).grid(row=0, column=3, padx=2)
        ttk.Button(
            thanh_cong_cu, text="Đổi vai trò", command=self._doi_vai_tro, state=state
        ).grid(row=0, column=4, padx=2)
        ttk.Button(
            thanh_cong_cu, text="Đặt lại mật khẩu", command=self._dat_lai_mat_khau, state=state
        ).grid(row=0, column=5, padx=2)
        ttk.Button(
            thanh_cong_cu, text="Khóa / Mở khóa", command=self._chuyen_doi_hoat_dong, state=state
        ).grid(row=0, column=6, padx=2)
        ttk.Button(
            thanh_cong_cu, text="Xóa", style="Danger.TButton",
            command=self._delete_nguoi_dung, state=state,
        ).grid(row=0, column=7, padx=2)

        self.tai_khoan_bang = BangDuLieu(tab, self.CAC_COT_TAI_KHOAN, height=15)
        self.tai_khoan_bang.grid(row=1, column=0, sticky="nsew")
        self.tai_khoan_bang.tag_configure("locked", foreground=cau_hinh.MAU_NGUY_HIEM)
        self.tai_khoan_bang.tag_configure("me", foreground=cau_hinh.MAU_CHINH)
        self.tai_khoan_bang.gan_click_doi(lambda _su_kien: self._doi_vai_tro())
        tao_sap_xep(self.tai_khoan_bang.cay)

        self.tai_khoan_thong_bao = ttk.Label(tab, text="", style="Hint.TLabel")
        self.tai_khoan_thong_bao.grid(row=2, column=0, sticky="w", pady=(6, 0))
        ttk.Label(
            tab,
            text="Lưu ý: không thể tự khóa, tự xóa hoặc tự hạ quyền tài khoản đang đăng nhập. "
                 "Hệ thống luôn cần ít nhất một Quản trị viên đang hoạt động.",
            style="Hint.TLabel", wraplength=980, justify="left",
        ).grid(row=3, column=0, sticky="w", pady=(2, 0))

    # ------------------------------------------------------------------
    def _build_sao_luu_tab(self) -> None:
        tab = self.tab_sao_luu
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(2, weight=1)

        thanh_cong_cu = ttk.Frame(tab)
        thanh_cong_cu.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        thanh_cong_cu.columnconfigure(2, weight=1)

        co_the_sao_luu = self.ngu_can.co_quyen("backup.manage")
        state = "normal" if co_the_sao_luu else "disabled"
        ttk.Button(
            thanh_cong_cu, text="Sao lưu ngay", style="Accent.TButton",
            command=self._tao_sao_luu, state=state,
        ).grid(row=0, column=0, padx=(0, 4))
        ttk.Button(
            thanh_cong_cu, text="Khôi phục bản đã chọn", command=self._khoi_phuc_sao_luu,
            state=state,
        ).grid(row=0, column=1, padx=4)
        ttk.Button(thanh_cong_cu, text="Mở thư mục backup", command=self._mo_sao_luu_thu_muc).grid(
            row=0, column=3, padx=4
        )
        ttk.Button(thanh_cong_cu, text="Làm mới", command=self._lam_moi_cac_ban_sao_luu).grid(
            row=0, column=4, padx=(4, 0)
        )

        ttk.Label(
            tab,
            text=f"Thư mục sao lưu: {self.ngu_can.sao_luu.thu_muc_sao_luu}",
            style="Hint.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(0, 4))

        self.sao_luu_bang = BangDuLieu(tab, self.CAC_COT_SAO_LUU, height=13)
        self.sao_luu_bang.grid(row=2, column=0, sticky="nsew")
        tao_sap_xep(self.sao_luu_bang.cay)

        ttk.Label(
            tab,
            text="Khôi phục sẽ ghi đè dữ liệu hiện tại. Hệ thống tự tạo bản sao lưu "
                 "“before_restore” trước khi khôi phục để có thể hoàn tác.",
            style="Hint.TLabel", wraplength=980, justify="left",
        ).grid(row=3, column=0, sticky="w", pady=(6, 0))

    # ------------------------------------------------------------------
    def _build_nhat_ky_tab(self) -> None:
        tab = self.tab_nhat_ky
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)

        thanh_cong_cu = ttk.Frame(tab)
        thanh_cong_cu.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        thanh_cong_cu.columnconfigure(2, weight=1)
        ttk.Button(thanh_cong_cu, text="Làm mới", command=self._lam_moi_logs).grid(
            row=0, column=0, padx=(0, 4)
        )
        ttk.Button(thanh_cong_cu, text="Mở file nhật ký", command=self._mo_nhat_ky_tep).grid(
            row=0, column=1, padx=4
        )
        ttk.Label(
            thanh_cong_cu, text=f"({cau_hinh.SO_DONG_CUOI_NHAT_KY} dòng gần nhất)", style="Hint.TLabel"
        ).grid(row=0, column=2, sticky="e")

        khung, self.nhat_ky_van_ban = tao_van_ban_cuon(tab, height=18, width=100, chi_doc=True)
        khung.grid(row=1, column=0, sticky="nsew")

    # ------------------------------------------------------------------
    # Vòng đời
    # ------------------------------------------------------------------
    def on_hien(self) -> None:
        self.lam_moi()
        self._lam_moi_hien_tai_tab()

    def lam_moi(self) -> None:
        """Nạp lại danh sách tài khoản."""
        cac_nguoi_dung = self.ngu_can.xac_thuc.cac_nguoi_dung()
        tu_khoa = self.bien_tim_kiem.get().strip().lower()
        if tu_khoa:
            cac_nguoi_dung = [
                nguoi_dung for nguoi_dung in cac_nguoi_dung
                if tu_khoa in nguoi_dung.ten_dang_nhap.lower()
                or tu_khoa in nguoi_dung.ho_ten.lower()
                or tu_khoa in nguoi_dung.nhan_vai_tro.lower()
            ]

        hien_tai_ten = getattr(self.ngu_can.nguoi_dung, "ten_dang_nhap", "")
        da_chon = self.tai_khoan_bang.iid_da_chon()
        self.tai_khoan_bang.clear()
        for index, nguoi_dung in enumerate(cac_nguoi_dung):
            tags = ["even" if index % 2 == 0 else "odd"]
            if not nguoi_dung.hoat_dong:
                tags.append("locked")
            if nguoi_dung.ten_dang_nhap == hien_tai_ten:
                tags.append("me")
            self.tai_khoan_bang.insert(
                (
                    nguoi_dung.ten_dang_nhap,
                    nguoi_dung.ho_ten,
                    nguoi_dung.nhan_vai_tro,
                    "Đang hoạt động" if nguoi_dung.hoat_dong else "Đã khóa",
                    "Có" if nguoi_dung.phai_doi_mat_khau else "Không",
                    nguoi_dung.tao_luc[:10] if nguoi_dung.tao_luc else "—",
                ),
                iid=nguoi_dung.ten_dang_nhap,
                tags=tuple(tags),
            )
        if da_chon and self.tai_khoan_bang.cay.exists(da_chon):
            self.tai_khoan_bang.cay.selection_set(da_chon)

        all_cac_nguoi_dung = self.ngu_can.xac_thuc.cac_nguoi_dung()
        hoat_dong = len([nguoi_dung for nguoi_dung in all_cac_nguoi_dung if nguoi_dung.hoat_dong])
        self.tom_tat_nhan.configure(
            text=(
                f"Tài khoản: {len(all_cac_nguoi_dung)}  ·  "
                f"Quản trị viên: {self.ngu_can.xac_thuc.dem_quan_tri()}  ·  "
                f"Đang hoạt động: {hoat_dong}"
            )
        )

    def _on_tab_changed(self, _su_kien=None) -> None:
        self._lam_moi_hien_tai_tab()

    def _lam_moi_hien_tai_tab(self) -> None:
        try:
            hien_tai = self.notebook.index(self.notebook.select())
        except tk.TclError:
            return
        if hien_tai == 1:
            self._lam_moi_cac_ban_sao_luu()
        elif hien_tai == 2:
            self._lam_moi_logs()

    # ------------------------------------------------------------------
    # Tài khoản
    # ------------------------------------------------------------------
    def _da_chon_ten_dang_nhap(self) -> str | None:
        ten_dang_nhap = self.tai_khoan_bang.iid_da_chon()
        if not ten_dang_nhap:
            showwarning(self, "Hãy chọn một tài khoản trong danh sách.", "Chưa chọn tài khoản")
            return None
        return ten_dang_nhap

    def _add_nguoi_dung(self) -> None:
        hop_thoai = HopThoaiThemNguoiDung(self, self.ngu_can)
        self.wait_window(hop_thoai)
        if hop_thoai.ten_dang_nhap_da_tao:
            self.lam_moi()
            self._dat_thong_bao(f"Đã tạo tài khoản “{hop_thoai.ten_dang_nhap_da_tao}”.")

    def _doi_vai_tro(self) -> None:
        ten_dang_nhap = self._da_chon_ten_dang_nhap()
        if not ten_dang_nhap:
            return
        nguoi_dung = self.ngu_can.xac_thuc.tim(ten_dang_nhap)
        if nguoi_dung is None:
            self.lam_moi()
            return
        hop_thoai = HopThoaiDoiVaiTro(self, self.ngu_can, nguoi_dung)
        self.wait_window(hop_thoai)
        if hop_thoai.changed:
            self.lam_moi()
            self._dat_thong_bao(f"Đã đổi vai trò tài khoản “{ten_dang_nhap}”.")

    def _dat_lai_mat_khau(self) -> None:
        ten_dang_nhap = self._da_chon_ten_dang_nhap()
        if not ten_dang_nhap:
            return
        nguoi_dung = self.ngu_can.xac_thuc.tim(ten_dang_nhap)
        if nguoi_dung is None:
            self.lam_moi()
            return
        hop_thoai = HopThoaiDatLaiMatKhau(self, self.ngu_can, nguoi_dung)
        self.wait_window(hop_thoai)
        if hop_thoai.changed:
            self.lam_moi()
            self._dat_thong_bao(f"Đã đặt lại mật khẩu cho “{ten_dang_nhap}”.")

    def _chuyen_doi_hoat_dong(self) -> None:
        ten_dang_nhap = self._da_chon_ten_dang_nhap()
        if not ten_dang_nhap:
            return
        nguoi_dung = self.ngu_can.xac_thuc.tim(ten_dang_nhap)
        if nguoi_dung is None:
            self.lam_moi()
            return

        action = "mở khóa" if not nguoi_dung.hoat_dong else "khóa"
        if not xac_nhan(
            self,
            f"Bạn có chắc muốn {action} tài khoản “{ten_dang_nhap}” ({nguoi_dung.ho_ten})?",
            "Khóa / Mở khóa tài khoản",
        ):
            return
        try:
            self.ngu_can.xac_thuc.dat_hoat_dong(ten_dang_nhap, not nguoi_dung.hoat_dong)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không đổi được trạng thái tài khoản")
            return
        self.lam_moi()
        self._dat_thong_bao(f"Đã {action} tài khoản “{ten_dang_nhap}”.")

    def _delete_nguoi_dung(self) -> None:
        ten_dang_nhap = self._da_chon_ten_dang_nhap()
        if not ten_dang_nhap:
            return
        nguoi_dung = self.ngu_can.xac_thuc.tim(ten_dang_nhap)
        if nguoi_dung is None:
            self.lam_moi()
            return
        if not xac_nhan(
            self,
            f"Xóa vĩnh viễn tài khoản “{ten_dang_nhap}” ({nguoi_dung.ho_ten})?\n"
            "Hành động này không thể hoàn tác.",
            "Xóa tài khoản",
        ):
            return
        try:
            self.ngu_can.xac_thuc.delete(ten_dang_nhap)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không xóa được tài khoản")
            return
        self.lam_moi()
        self._dat_thong_bao(f"Đã xóa tài khoản “{ten_dang_nhap}”.")

    def _dat_thong_bao(self, thong_bao: str) -> None:
        self.tai_khoan_thong_bao.configure(text=thong_bao)
        self.ung_dung.dat_trang_thai(thong_bao)
        self.after(5000, lambda: self.tai_khoan_thong_bao.configure(text=""))

    # ------------------------------------------------------------------
    # Sao lưu / khôi phục
    # ------------------------------------------------------------------
    def _lam_moi_cac_ban_sao_luu(self) -> None:
        cac_ban_sao_luu = self.ngu_can.sao_luu.danh_sach_cac_ban_sao_luu()
        self._sao_luu_paths = {}
        self.sao_luu_bang.clear()
        for index, muc in enumerate(cac_ban_sao_luu):
            self._sao_luu_paths[muc["name"]] = muc["path"]
            self.sao_luu_bang.insert(
                (muc["name"], muc["created_at"], f"{muc['size_kb']:.1f} KB"),
                iid=muc["name"],
                tags=("even" if index % 2 == 0 else "odd",),
            )

    def _tao_sao_luu(self) -> None:
        try:
            path = self.ngu_can.sao_luu.tao_ban_sao_luu(label="manual")
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không sao lưu được")
            return
        self._lam_moi_cac_ban_sao_luu()
        showinfo(self, f"Đã tạo bản sao lưu:\n{path}", "Sao lưu thành công")

    def _khoi_phuc_sao_luu(self) -> None:
        name = self.sao_luu_bang.iid_da_chon()
        if not name:
            showwarning(self, "Hãy chọn một bản sao lưu để khôi phục.", "Chưa chọn bản sao lưu")
            return
        path = self._sao_luu_paths.get(name, "")
        if not path:
            hien_loi(self, LoiTuyenDung("Không tìm thấy file sao lưu đã chọn."))
            return
        if not xac_nhan(
            self,
            f"Khôi phục dữ liệu từ:\n{name}\n\n"
            "Toàn bộ dữ liệu hiện tại sẽ bị ghi đè. Tiếp tục?",
            "Khôi phục dữ liệu",
        ):
            return
        try:
            restored = self.ngu_can.sao_luu.khoi_phuc(path)
            self.ngu_can.tai_lai_tat_ca(giu_phien=True)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không khôi phục được dữ liệu")
            return

        self._lam_moi_cac_ban_sao_luu()
        self.ung_dung.lam_moi_tat_ca()
        showinfo(
            self,
            f"Đã khôi phục {restored} file dữ liệu.\n"
            "Bản sao lưu trước khi khôi phục nằm trong thư mục data/backup/.",
            "Khôi phục thành công",
        )
        if self.ngu_can.nguoi_dung is None:
            showwarning(
                self.ung_dung,
                "Tài khoản đang đăng nhập không còn trong dữ liệu vừa khôi phục.\n"
                "Vui lòng đăng nhập lại.",
                "Cần đăng nhập lại",
            )
            self.ung_dung.dang_xuat_requested = True
            self.ung_dung.destroy()

    def _mo_sao_luu_thu_muc(self) -> None:
        os.makedirs(self.ngu_can.sao_luu.thu_muc_sao_luu, exist_ok=True)
        if hasattr(os, "startfile"):
            os.startfile(self.ngu_can.sao_luu.thu_muc_sao_luu)  # type: ignore[attr-defined]
        else:
            showinfo(self, self.ngu_can.sao_luu.thu_muc_sao_luu, "Thư mục sao lưu")

    # ------------------------------------------------------------------
    # Nhật ký
    # ------------------------------------------------------------------
    def _lam_moi_logs(self) -> None:
        noi_dung = doc_cuoi(cau_hinh.SO_DONG_CUOI_NHAT_KY)
        dat_van_ban(self.nhat_ky_van_ban, noi_dung, chi_doc=True)
        self.nhat_ky_van_ban.see("end")

    def _mo_nhat_ky_tep(self) -> None:
        if not os.path.exists(cau_hinh.TEP_NHAT_KY):
            showwarning(self, "Chưa có file nhật ký hoạt động.", "Chưa có nhật ký")
            return
        if hasattr(os, "startfile"):
            os.startfile(cau_hinh.TEP_NHAT_KY)  # type: ignore[attr-defined]
        else:
            showinfo(self, cau_hinh.TEP_NHAT_KY, "File nhật ký")


# ----------------------------------------------------------------------
# Hộp thoại
# ----------------------------------------------------------------------
class HopThoaiThemNguoiDung(tk.Toplevel):
    """Tạo tài khoản mới với vai trò tùy chọn (Quản trị viên)."""

    def __init__(self, master, ngu_can) -> None:
        super().__init__(master)
        self.ngu_can = ngu_can
        self.ten_dang_nhap_da_tao = ""
        self.title("Thêm tài khoản")
        self.resizable(False, False)
        self.configure(bg=cau_hinh.MAU_NEN)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        phan_than = ttk.Frame(self, padding=16)
        phan_than.grid(row=0, column=0, sticky="nsew")
        phan_than.columnconfigure(0, weight=1)

        ttk.Label(phan_than, text="Tạo tài khoản người dùng", style="Subtitle.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 10)
        )

        self.ho_ten = ONhapCoNhan(phan_than, "Họ tên", bat_buoc=True)
        self.ho_ten.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        self.ten_dang_nhap = ONhapCoNhan(phan_than, "Tên đăng nhập", bat_buoc=True)
        self.ten_dang_nhap.grid(row=2, column=0, sticky="ew", pady=(0, 6))
        self.mat_khau = ONhapCoNhan(phan_than, "Mật khẩu", show="*", bat_buoc=True)
        self.mat_khau.grid(row=3, column=0, sticky="ew", pady=(0, 6))
        self.xac_nhan = ONhapCoNhan(phan_than, "Nhập lại mật khẩu", show="*", bat_buoc=True)
        self.xac_nhan.grid(row=4, column=0, sticky="ew", pady=(0, 6))
        self.vai_tro = HopChonCoNhan(phan_than, "Vai trò", VAI_TRO_CAC_LUA_CHON)
        self.vai_tro.grid(row=5, column=0, sticky="ew", pady=(0, 4))
        self.vai_tro.set(ROLE_LABELS["recruiter"])

        ttk.Label(
            phan_than,
            text="Tên đăng nhập 4–20 ký tự (chữ, số, dấu _).\n"
                 "Mật khẩu tối thiểu 8 ký tự, có chữ cái và chữ số.",
            style="Hint.TLabel", justify="left",
        ).grid(row=6, column=0, sticky="w", pady=(0, 10))

        cac_nut = ttk.Frame(phan_than)
        cac_nut.grid(row=7, column=0, sticky="e")
        ttk.Button(cac_nut, text="Hủy", command=self.destroy).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(
            cac_nut, text="Tạo tài khoản", style="Accent.TButton", command=self._luu
        ).grid(row=0, column=1)

        self.bind("<Return>", lambda _su_kien: self._luu())
        self.bind("<Escape>", lambda _su_kien: self.destroy())
        canh_giua_cua_so(self, 420, 520)
        self.transient(master)
        self.grab_set()
        self.after(120, self.ho_ten.focus)

    def _da_chon_vai_tro(self) -> str:
        label = self.vai_tro.get()
        for ma, text in ROLE_LABELS.items():
            if text == label:
                return ma
        return "recruiter"

    def _luu(self) -> None:
        vai_tro = self._da_chon_vai_tro()
        try:
            nguoi_dung = self.ngu_can.xac_thuc.register(
                self.ten_dang_nhap.get(),
                self.ho_ten.get(),
                self.mat_khau.get(),
                self.xac_nhan.get(),
            )
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không tạo được tài khoản")
            return

        if vai_tro != nguoi_dung.vai_tro:
            try:
                self.ngu_can.xac_thuc.doi_vai_tro(nguoi_dung.ten_dang_nhap, vai_tro)
            except LoiTuyenDung as exc:
                showwarning(
                    self,
                    f"Đã tạo tài khoản “{nguoi_dung.ten_dang_nhap}” với vai trò Nhân viên tuyển dụng, "
                    f"nhưng chưa đổi được sang {ROLE_LABELS.get(vai_tro, vai_tro)}:\n{exc}",
                    "Tạo tài khoản một phần",
                )
                self.ten_dang_nhap_da_tao = nguoi_dung.ten_dang_nhap
                self.destroy()
                return

        self.ten_dang_nhap_da_tao = nguoi_dung.ten_dang_nhap
        showinfo(
            self,
            f"Đã tạo tài khoản “{nguoi_dung.ten_dang_nhap}” ({ROLE_LABELS.get(vai_tro, vai_tro)}).",
            "Tạo tài khoản thành công",
        )
        self.destroy()


class HopThoaiDoiVaiTro(tk.Toplevel):
    """Đổi vai trò của một tài khoản."""

    def __init__(self, master, ngu_can, nguoi_dung) -> None:
        super().__init__(master)
        self.ngu_can = ngu_can
        self.nguoi_dung = nguoi_dung
        self.changed = False
        self.title("Đổi vai trò")
        self.resizable(False, False)
        self.configure(bg=cau_hinh.MAU_NEN)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        phan_than = ttk.Frame(self, padding=16)
        phan_than.grid(row=0, column=0, sticky="nsew")
        phan_than.columnconfigure(0, weight=1)

        ttk.Label(phan_than, text="Đổi vai trò tài khoản", style="Subtitle.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 8)
        )
        ttk.Label(
            phan_than,
            text=f"{nguoi_dung.ten_dang_nhap} – {nguoi_dung.ho_ten}",
            style="Section.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(0, 8))

        self.vai_tro = HopChonCoNhan(phan_than, "Vai trò mới", VAI_TRO_CAC_LUA_CHON)
        self.vai_tro.grid(row=2, column=0, sticky="ew", pady=(0, 4))
        self.vai_tro.set(nguoi_dung.nhan_vai_tro)

        ttk.Label(
            phan_than,
            text="Quản trị viên: lập vị trí và giao nhân viên phụ trách, xóa dữ liệu,\n"
                 "quản lý tài khoản, sao lưu/khôi phục. Nhân viên tuyển dụng: xử lý hồ sơ\n"
                 "và phỏng vấn cho các vị trí được giao.",
            style="Hint.TLabel", justify="left",
        ).grid(row=3, column=0, sticky="w", pady=(0, 12))

        cac_nut = ttk.Frame(phan_than)
        cac_nut.grid(row=4, column=0, sticky="e")
        ttk.Button(cac_nut, text="Hủy", command=self.destroy).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(cac_nut, text="Lưu", style="Accent.TButton", command=self._luu).grid(
            row=0, column=1
        )

        self.bind("<Return>", lambda _su_kien: self._luu())
        self.bind("<Escape>", lambda _su_kien: self.destroy())
        canh_giua_cua_so(self, 420, 300)
        self.transient(master)
        self.grab_set()
        self.after(120, lambda: self.vai_tro.widget.focus_set())

    def _luu(self) -> None:
        label = self.vai_tro.get()
        vai_tro = next((ma for ma, text in ROLE_LABELS.items() if text == label), None)
        if vai_tro is None:
            showwarning(self, "Vui lòng chọn vai trò hợp lệ.", "Vai trò không hợp lệ")
            return
        if vai_tro == self.nguoi_dung.vai_tro:
            self.destroy()
            return
        try:
            self.ngu_can.xac_thuc.doi_vai_tro(self.nguoi_dung.ten_dang_nhap, vai_tro)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không đổi được vai trò")
            return
        self.changed = True
        showinfo(
            self,
            f"Tài khoản “{self.nguoi_dung.ten_dang_nhap}” đã chuyển sang {ROLE_LABELS[vai_tro]}.",
            "Đổi vai trò thành công",
        )
        self.destroy()


class HopThoaiDatLaiMatKhau(tk.Toplevel):
    """Quản trị viên đặt lại mật khẩu cho người dùng khác."""

    def __init__(self, master, ngu_can, nguoi_dung) -> None:
        super().__init__(master)
        self.ngu_can = ngu_can
        self.nguoi_dung = nguoi_dung
        self.changed = False
        self.title("Đặt lại mật khẩu")
        self.resizable(False, False)
        self.configure(bg=cau_hinh.MAU_NEN)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        phan_than = ttk.Frame(self, padding=16)
        phan_than.grid(row=0, column=0, sticky="nsew")
        phan_than.columnconfigure(0, weight=1)

        ttk.Label(phan_than, text="Đặt lại mật khẩu", style="Subtitle.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 8)
        )
        ttk.Label(
            phan_than,
            text=f"{nguoi_dung.ten_dang_nhap} – {nguoi_dung.ho_ten}",
            style="Section.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(0, 8))

        self.mat_khau = ONhapCoNhan(phan_than, "Mật khẩu mới", show="*", bat_buoc=True)
        self.mat_khau.grid(row=2, column=0, sticky="ew", pady=(0, 6))
        self.xac_nhan = ONhapCoNhan(phan_than, "Nhập lại mật khẩu mới", show="*", bat_buoc=True)
        self.xac_nhan.grid(row=3, column=0, sticky="ew", pady=(0, 6))

        ttk.Button(
            phan_than, text="Tạo mật khẩu ngẫu nhiên", command=self._tao
        ).grid(row=4, column=0, sticky="w", pady=(0, 6))

        ttk.Label(
            phan_than,
            text="Mật khẩu tối thiểu 8 ký tự, có chữ cái và chữ số.\n"
                 "Người dùng sẽ phải đổi mật khẩu ở lần đăng nhập kế tiếp.",
            style="Hint.TLabel", justify="left",
        ).grid(row=5, column=0, sticky="w", pady=(0, 12))

        cac_nut = ttk.Frame(phan_than)
        cac_nut.grid(row=6, column=0, sticky="e")
        ttk.Button(cac_nut, text="Hủy", command=self.destroy).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(cac_nut, text="Đặt lại", style="Accent.TButton", command=self._luu).grid(
            row=0, column=1
        )

        self.bind("<Return>", lambda _su_kien: self._luu())
        self.bind("<Escape>", lambda _su_kien: self.destroy())
        canh_giua_cua_so(self, 420, 390)
        self.transient(master)
        self.grab_set()
        self.after(120, self.mat_khau.focus)

    def _tao(self) -> None:
        mat_khau = bao_mat.tao_mat_khau(10)
        self.mat_khau.set(mat_khau)
        self.xac_nhan.set(mat_khau)
        showinfo(
            self,
            f"Mật khẩu tạm thời:\n\n{mat_khau}\n\nHãy sao chép và gửi cho người dùng.",
            "Mật khẩu ngẫu nhiên",
        )

    def _luu(self) -> None:
        mat_khau = self.mat_khau.get()
        if mat_khau != self.xac_nhan.get():
            showwarning(self, "Mật khẩu nhập lại không khớp.", "Kiểm tra lại mật khẩu")
            return
        try:
            self.ngu_can.xac_thuc.dat_lai_mat_khau(self.nguoi_dung.ten_dang_nhap, mat_khau)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không đặt lại được mật khẩu")
            return
        self.changed = True
        showinfo(
            self,
            f"Đã đặt lại mật khẩu cho “{self.nguoi_dung.ten_dang_nhap}”.\n"
            "Người dùng phải đổi mật khẩu khi đăng nhập lần tới.",
            "Đặt lại mật khẩu thành công",
        )
        self.destroy()
