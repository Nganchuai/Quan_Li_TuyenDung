"""Cửa sổ đăng nhập (customtkinter) và đổi mật khẩu.

Không có tự đăng ký: tài khoản do Quản trị viên tạo ở tab Quản trị.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

import cau_hinh
from ui.chu_de import cau_hinh_kieu
from ui.cua_so_ung_tuyen import CuaSoUngTuyen
from ui.dung_chung import canh_giua_cua_so, hien_loi, huy_hen_gio_va_dong, showinfo
from ui.widgets.o_nhap_co_nhan import ONhapCoNhan
from utils.ngoai_le import LoiTuyenDung


class CuaSoDangNhap(ctk.CTk):
    """Màn hình đăng nhập (UC01). Không tự đăng ký: Quản trị viên cấp tài khoản."""

    def __init__(self, ngu_can) -> None:
        super().__init__(fg_color=cau_hinh.MAU_NEN)
        self.ngu_can = ngu_can
        self.ket_qua_nguoi_dung = None
        self.title("Đăng nhập – " + cau_hinh.TIEU_DE_UNG_DUNG)
        self.resizable(False, False)
        cau_hinh_kieu(self)  # ttk style cho các hộp thoại con (đổi mật khẩu, cổng ứng tuyển)
        self.protocol("WM_DELETE_WINDOW", self._huy)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        font = lambda co, dam=False: ctk.CTkFont(cau_hinh.HO_CHU, co, "bold" if dam else "normal")

        # --- Cột trái: thương hiệu ------------------------------------------
        trai = ctk.CTkFrame(self, width=370, corner_radius=0, fg_color=cau_hinh.MAU_THANH_BEN)
        trai.grid(row=0, column=0, sticky="ns")
        trai.grid_propagate(False)
        ctk.CTkLabel(trai, text="◆  RecruitHub", text_color="white", font=font(20, True)).place(x=40, y=40)
        ctk.CTkLabel(
            trai, text="Tuyển đúng người,\nđúng thời điểm.", text_color="white",
            font=font(28, True), justify="left",
        ).place(x=40, y=110)
        ctk.CTkLabel(
            trai, text=("Theo dõi trọn vẹn hành trình của mỗi ứng viên –\n"
                        "từ lúc nộp hồ sơ đến ngày nhận việc."),
            text_color="#93A4C3", font=font(12), justify="left",
        ).place(x=40, y=200)
        for index, (tieu_de, mo_ta) in enumerate((
            ("Quy trình xuyên suốt", "Ứng tuyển → Sàng lọc → Phỏng vấn → Offer"),
            ("Phân công rõ ràng", "Mỗi vị trí có một nhân viên phụ trách"),
            ("Số liệu tức thời", "Funnel tuyển dụng và hiệu quả từng nguồn"),
        )):
            y = 275 + index * 62
            ctk.CTkLabel(
                trai, text="✓", width=34, height=34, corner_radius=10, text_color="#60A5FA",
                font=font(15, True), fg_color=cau_hinh.MAU_THANH_BEN_HOVER,
            ).place(x=40, y=y)
            ctk.CTkLabel(trai, text=tieu_de, text_color="white", font=font(13, True)).place(x=88, y=y - 3)
            ctk.CTkLabel(trai, text=mo_ta, text_color="#93A4C3", font=font(11)).place(x=88, y=y + 17)
        ctk.CTkLabel(
            trai, text=f"Phiên bản {cau_hinh.PHIEN_BAN_UNG_DUNG}  ·  Học phần Lập trình Python",
            text_color="#64748B", font=font(10),
        ).place(x=40, rely=1.0, y=-38)

        # --- Cột phải: form ---------------------------------------------------
        the = ctk.CTkFrame(self, fg_color=cau_hinh.MAU_THE, corner_radius=18,
                           border_width=1, border_color=cau_hinh.MAU_VIEN)
        the.grid(row=0, column=1, sticky="nsew", padx=32, pady=32)
        the.columnconfigure(0, weight=1)
        px = 36

        ctk.CTkLabel(the, text="Đăng nhập", text_color=cau_hinh.MAU_CHINH,
                     font=font(24, True)).grid(row=0, column=0, sticky="w", padx=px, pady=(34, 2))
        ctk.CTkLabel(
            the, text="Chào mừng bạn quay lại! Vui lòng nhập tài khoản được cấp.",
            text_color=cau_hinh.MAU_NHAT, font=font(12),
        ).grid(row=1, column=0, sticky="w", padx=px, pady=(0, 20))

        ctk.CTkLabel(the, text="Tên đăng nhập", font=font(12, True)).grid(row=2, column=0, sticky="w", padx=px)
        self.o_ten = ctk.CTkEntry(the, height=42, corner_radius=10, placeholder_text="Nhập tên đăng nhập")
        self.o_ten.grid(row=3, column=0, sticky="ew", padx=px, pady=(4, 12))
        ctk.CTkLabel(the, text="Mật khẩu", font=font(12, True)).grid(row=4, column=0, sticky="w", padx=px)
        self.o_mat_khau = ctk.CTkEntry(the, height=42, corner_radius=10, show="•",
                                       placeholder_text="Nhập mật khẩu")
        self.o_mat_khau.grid(row=5, column=0, sticky="ew", padx=px, pady=(4, 8))

        dong = ctk.CTkFrame(the, fg_color="transparent")
        dong.grid(row=6, column=0, sticky="ew", padx=px)
        dong.columnconfigure(1, weight=1)
        self.hien_mat_khau = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            dong, text="Hiện mật khẩu", variable=self.hien_mat_khau, font=font(12),
            command=self._chuyen_doi_mat_khau, checkbox_width=18, checkbox_height=18,
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkButton(
            dong, text="Quên mật khẩu?", width=10, height=24, fg_color="transparent",
            text_color=cau_hinh.MAU_CHINH_NHAT, hover_color="#E8EEF9", font=font(12),
            command=self._quen_mat_khau,
        ).grid(row=0, column=2, sticky="e")

        self.nhan_loi = ctk.CTkLabel(the, text="", text_color=cau_hinh.MAU_NGUY_HIEM,
                                     font=font(11), justify="left", wraplength=380)
        self.nhan_loi.grid(row=7, column=0, sticky="w", padx=px, pady=(6, 2))

        ctk.CTkButton(
            the, text="Đăng nhập", height=44, corner_radius=10, font=font(13, True),
            fg_color=cau_hinh.MAU_CHINH_NHAT, hover_color=cau_hinh.MAU_CHINH,
            command=self._dang_nhap,
        ).grid(row=8, column=0, sticky="ew", padx=px)

        ngan = ctk.CTkFrame(the, fg_color="transparent")
        ngan.grid(row=9, column=0, sticky="ew", padx=px, pady=14)
        ngan.columnconfigure((0, 2), weight=1)
        ctk.CTkFrame(ngan, height=2, corner_radius=0, fg_color="#CBD5E1").grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(ngan, text="  hoặc  ", text_color=cau_hinh.MAU_NHAT, font=font(11)).grid(row=0, column=1)
        ctk.CTkFrame(ngan, height=2, corner_radius=0, fg_color="#CBD5E1").grid(row=0, column=2, sticky="ew")

        self.ung_tuyen_nut = ctk.CTkButton(
            the, text="Bạn là ứng viên? Nộp hồ sơ trực tuyến  →", height=40, corner_radius=10,
            fg_color="transparent", border_width=1, border_color=cau_hinh.MAU_VIEN,
            text_color=cau_hinh.MAU_CHINH, hover_color="#EEF2FF", font=font(12),
            command=self._mo_cong,
        )
        self.ung_tuyen_nut.grid(row=10, column=0, sticky="ew", padx=px)

        if ngu_can.thong_tin_chay_dau:
            ghi_chu = ("Lần đầu sử dụng: tài khoản quản trị đã được khởi tạo.\n"
                       "Mật khẩu tạm thời nằm trong tệp data/FIRST_RUN_ADMIN.txt.")
        else:
            ghi_chu = "Chưa có tài khoản? Vui lòng liên hệ Quản trị viên\nđể được cấp quyền truy cập."
        ctk.CTkLabel(the, text=ghi_chu, text_color=cau_hinh.MAU_NHAT, font=font(11),
                     justify="center").grid(row=11, column=0, padx=px, pady=(16, 28))

        self.bind("<Return>", lambda _su_kien: self._dang_nhap())
        self.bind("<Escape>", lambda _su_kien: self._huy())
        canh_giua_cua_so(self, 960, 660)
        self.after(150, self.o_ten.focus_set)

    # ------------------------------------------------------------------
    def _chuyen_doi_mat_khau(self) -> None:
        self.o_mat_khau.configure(show="" if self.hien_mat_khau.get() else "•")

    def _quen_mat_khau(self) -> None:
        showinfo(
            self,
            "Vì lý do bảo mật, mật khẩu chỉ được đặt lại bởi Quản trị viên.\n"
            "Hãy liên hệ Quản trị viên để nhận mật khẩu tạm thời, sau đó đổi lại khi đăng nhập.",
        )

    def _dang_nhap(self) -> None:
        if not self.o_ten.get().strip() or not self.o_mat_khau.get():
            self.nhan_loi.configure(text="Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.")
            return
        try:
            nguoi_dung = self.ngu_can.xac_thuc.dang_nhap(self.o_ten.get(), self.o_mat_khau.get())
        except LoiTuyenDung as exc:
            self.nhan_loi.configure(text=str(exc))
            self.o_mat_khau.delete(0, "end")
            self.o_mat_khau.focus_set()
            return
        self.ket_qua_nguoi_dung = nguoi_dung
        self.destroy()

    def _mo_cong(self) -> None:
        """Mở cổng ứng tuyển công khai ngay từ màn hình đăng nhập."""
        hop_thoai = CuaSoUngTuyen(self, self.ngu_can)
        self.wait_window(hop_thoai)
        self.o_ten.focus_set()

    def _huy(self) -> None:
        self.ket_qua_nguoi_dung = None
        self.destroy()

    def destroy(self) -> None:
        huy_hen_gio_va_dong(self)
        super().destroy()


class HopThoaiDoiMatKhau(tk.Toplevel):
    """Đổi mật khẩu của người dùng đang đăng nhập."""

    def __init__(self, master, ngu_can, forced: bool = False) -> None:
        super().__init__(master)
        self.ngu_can = ngu_can
        self.forced = forced
        self.changed = False
        self.title("Đổi mật khẩu")
        self.resizable(False, False)
        self.configure(bg=cau_hinh.MAU_NEN)
        self.protocol("WM_DELETE_WINDOW", self._close)

        phan_than = ttk.Frame(self, padding=16)
        phan_than.grid(row=0, column=0, sticky="nsew")
        phan_than.columnconfigure(0, weight=1)

        if forced:
            ttk.Label(
                phan_than,
                text="Tài khoản của bạn đang dùng mật khẩu tạm thời.\nVui lòng đổi mật khẩu trước khi tiếp tục.",
                style="Hint.TLabel", justify="left",
            ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        self.old = ONhapCoNhan(phan_than, "Mật khẩu hiện tại", show="*", bat_buoc=True)
        self.old.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        self.new = ONhapCoNhan(phan_than, "Mật khẩu mới", show="*", bat_buoc=True)
        self.new.grid(row=2, column=0, sticky="ew", pady=(0, 6))
        self.xac_nhan = ONhapCoNhan(phan_than, "Nhập lại mật khẩu mới", show="*", bat_buoc=True)
        self.xac_nhan.grid(row=3, column=0, sticky="ew", pady=(0, 6))

        ttk.Label(
            phan_than, text="Mật khẩu tối thiểu 8 ký tự, gồm chữ cái và chữ số.",
            style="Hint.TLabel",
        ).grid(row=4, column=0, sticky="w", pady=(0, 10))

        cac_nut = ttk.Frame(phan_than)
        cac_nut.grid(row=5, column=0, sticky="e")
        ttk.Button(cac_nut, text="Hủy", command=self._close).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(
            cac_nut, text="Đổi mật khẩu", style="Accent.TButton", command=self._luu
        ).grid(row=0, column=1)

        self.bind("<Return>", lambda _su_kien: self._luu())
        self.bind("<Escape>", lambda _su_kien: self._close())
        canh_giua_cua_so(self, 400, 400)
        self.transient(master)
        self.grab_set()
        self.after(120, self.old.focus if not forced else self.new.focus)

    def _luu(self) -> None:
        try:
            self.ngu_can.xac_thuc.doi_mat_khau(
                self.old.get(), self.new.get(), self.xac_nhan.get()
            )
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không đổi được mật khẩu")
            return
        self.changed = True
        showinfo(self, "Đã đổi mật khẩu thành công.")
        self.destroy()

    def _close(self) -> None:
        if self.forced and not self.changed:
            if not self._xac_nhan_skip():
                return
        self.destroy()

    def _xac_nhan_skip(self) -> bool:
        from tkinter import messagebox

        return messagebox.askyesno(
            "Chưa đổi mật khẩu",
            "Bạn chưa đổi mật khẩu tạm thời. Tiếp tục sử dụng mật khẩu này?",
            parent=self,
        )
