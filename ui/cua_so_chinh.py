"""``CuaSoChinh`` – cửa sổ chính (customtkinter): menu, sidebar điều hướng, thanh trạng thái."""

from __future__ import annotations

import traceback
import tkinter as tk
from datetime import date
from tkinter import messagebox, simpledialog, ttk

import customtkinter as ctk

import cau_hinh
from ui.khung_quan_tri import KhungQuanTri
from ui.khung_ung_vien import KhungUngVien
from ui.dung_chung import hien_loi, huy_hen_gio_va_dong, showinfo
from ui.cua_so_ung_tuyen import CuaSoUngTuyen
from ui.hop_thoai_nhap_cong_viec import HopThoaiNhapCongViec
from ui.khung_phong_van import KhungPhongVan
from ui.cua_so_dang_nhap import HopThoaiDoiMatKhau
from ui.khung_tien_trinh import KhungTienTrinh
from ui.khung_vi_tri import KhungViTri
from ui.khung_thong_ke import KhungThongKe
from ui.chu_de import cau_hinh_kieu
from storage.kho_du_lieu_json import KhoDuLieuJson
from utils.ngoai_le import LoiTuyenDung
from utils.nhat_ky import lay_logger
from utils.thong_tin_he_thong import dinh_dang_thong_tin_he_thong
from utils.kiem_tra_du_lieu import ki_tu_dau


class CuaSoChinh(ctk.CTk):
    """Cửa sổ chính: menu + các tab chức năng + thanh trạng thái."""

    def __init__(self, ngu_can) -> None:
        super().__init__()
        self.ngu_can = ngu_can
        self.dang_xuat_requested = False
        self._nhat_ky = lay_logger("ui")

        self.title(f"{cau_hinh.TIEU_DE_UNG_DUNG} – {ngu_can.nguoi_dung.ho_ten} ({ngu_can.nguoi_dung.nhan_vai_tro})")
        self.geometry(cau_hinh.KICH_THUOC_CUA_SO)
        self.minsize(*cau_hinh.KICH_THUOC_TOI_THIEU)
        cau_hinh_kieu(self)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.report_callback_exception = self._handle_exception

        self._build_menu()
        self._build_layout()
        self.bind("<Control-q>", lambda _su_kien: self._on_close())
        self.bind("<F5>", lambda _su_kien: self.lam_moi_tat_ca())
        self.after(300, self._lam_moi_statusbar)
        self.after(500, self._maybe_bat_buoc_mat_khau_doi)

    # ------------------------------------------------------------------
    # Menu
    # ------------------------------------------------------------------
    def _build_menu(self) -> None:
        menubar = tk.Menu(self)

        tep_menu = tk.Menu(menubar, tearoff=0)
        tep_menu.add_command(label="Xuất báo cáo CSV (ứng viên)", command=lambda: self._xuat("csv"))
        tep_menu.add_command(label="Xuất báo cáo CSV (pipeline)", command=lambda: self._xuat("pipeline"))
        tep_menu.add_command(label="Xuất báo cáo JSON", command=lambda: self._xuat("json"))
        tep_menu.add_command(label="Xuất báo cáo TXT", command=lambda: self._xuat("txt"))
        tep_menu.add_command(label="Xuất tất cả báo cáo", command=lambda: self._xuat("all"))
        tep_menu.add_separator()
        tep_menu.add_command(label="Thoát", accelerator="Ctrl+Q", command=self._on_close)
        menubar.add_cascade(label="Tệp", menu=tep_menu)

        du_lieu_menu = tk.Menu(menubar, tearoff=0)
        du_lieu_menu.add_command(label="Làm mới dữ liệu", accelerator="F5", command=self.lam_moi_tat_ca)
        du_lieu_menu.add_separator()
        du_lieu_menu.add_command(
            label="Sao lưu dữ liệu…", command=self._sao_luu_now,
            state="normal" if self.ngu_can.co_quyen("backup.manage") else "disabled",
        )
        du_lieu_menu.add_command(
            label="Khôi phục dữ liệu (Quản trị)…",
            command=lambda: self.hien_tab("Quản trị"),
            state="normal" if self.ngu_can.co_quyen("backup.manage") else "disabled",
        )
        du_lieu_menu.add_command(
            label="Sinh dữ liệu mẫu…", command=self._tao_mau,
            state="normal" if self.ngu_can.co_quyen("sample.generate") else "disabled",
        )
        menubar.add_cascade(label="Dữ liệu", menu=du_lieu_menu)

        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(
            label="Cổng ứng tuyển (nộp hồ sơ)…", command=self._mo_cong,
        )
        tools_menu.add_command(
            label="Lấy việc làm từ API/Crawl…", command=self._mo_nhap,
            state="normal" if self.ngu_can.co_quyen("job.import") else "disabled",
        )
        tools_menu.add_command(label="Thông tin hệ thống", command=self._hien_he_thong_thong_tin)
        menubar.add_cascade(label="Công cụ", menu=tools_menu)

        tai_khoan_menu = tk.Menu(menubar, tearoff=0)
        tai_khoan_menu.add_command(label="Đổi mật khẩu…", command=self._doi_mat_khau)
        tai_khoan_menu.add_command(
            label="Quản lý tài khoản (Quản trị)",
            command=lambda: self.hien_tab("Quản trị"),
            state="normal" if self.ngu_can.co_quyen("user.manage") else "disabled",
        )
        tai_khoan_menu.add_separator()
        tai_khoan_menu.add_command(label="Đăng xuất", command=self._dang_xuat)
        menubar.add_cascade(label="Tài khoản", menu=tai_khoan_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Hướng dẫn sử dụng", command=self._hien_help)
        help_menu.add_command(label="Giới thiệu", command=self._hien_about)
        menubar.add_cascade(label="Trợ giúp", menu=help_menu)

        self.config(menu=menubar)

    # ------------------------------------------------------------------
    # Giao diện
    # ------------------------------------------------------------------
    def _build_layout(self) -> None:
        """Sidebar điều hướng (customtkinter) + thanh tiêu đề + vùng nội dung + thanh trạng thái."""
        self.configure(fg_color=cau_hinh.MAU_NEN)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        nguoi_dung = self.ngu_can.nguoi_dung

        # --- Sidebar -----------------------------------------------------
        thanh_ben = ctk.CTkFrame(self, width=232, corner_radius=0, fg_color=cau_hinh.MAU_THANH_BEN)
        thanh_ben.grid(row=0, column=0, rowspan=2, sticky="ns")
        thanh_ben.grid_propagate(False)
        thanh_ben.columnconfigure(0, weight=1)
        thanh_ben.rowconfigure(2, weight=1)

        ctk.CTkLabel(
            thanh_ben, text="◆  RecruitHub", text_color="white",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 20, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(22, 0))
        ctk.CTkLabel(
            thanh_ben, text="Hệ thống quản lý tuyển dụng", text_color="#93A4C3",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 11),
        ).grid(row=1, column=0, sticky="nw", padx=22, pady=(0, 18))

        menu_nav = ctk.CTkFrame(thanh_ben, fg_color="transparent")
        menu_nav.grid(row=2, column=0, sticky="new", padx=12)
        menu_nav.columnconfigure(0, weight=1)

        the_nguoi_dung = ctk.CTkFrame(thanh_ben, fg_color="#172A52", corner_radius=12)
        the_nguoi_dung.grid(row=3, column=0, sticky="ew", padx=12, pady=12)
        the_nguoi_dung.columnconfigure(1, weight=1)
        ctk.CTkLabel(
            the_nguoi_dung, text=ki_tu_dau(nguoi_dung.ho_ten), width=40, height=40,
            corner_radius=20, fg_color=cau_hinh.MAU_CHINH_NHAT, text_color="white",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 14, "bold"),
        ).grid(row=0, column=0, rowspan=2, padx=(10, 8), pady=10)
        self._tieu_de_nguoi_dung = ctk.CTkLabel(
            the_nguoi_dung, text=nguoi_dung.ho_ten, text_color="white", anchor="w",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 12, "bold"),
        )
        self._tieu_de_nguoi_dung.grid(row=0, column=1, sticky="sw", pady=(10, 0))
        ctk.CTkLabel(
            the_nguoi_dung, text=nguoi_dung.nhan_vai_tro, text_color="#93A4C3", anchor="w",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 11),
        ).grid(row=1, column=1, sticky="nw", pady=(0, 10))
        cac_nut_tk = ctk.CTkFrame(the_nguoi_dung, fg_color="transparent")
        cac_nut_tk.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 10))
        cac_nut_tk.columnconfigure((0, 1), weight=1)
        ctk.CTkButton(
            cac_nut_tk, text="Đổi mật khẩu", height=28, fg_color="transparent",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 11),
            border_width=1, border_color="#3B5998", hover_color=cau_hinh.MAU_THANH_BEN_HOVER,
            command=self._doi_mat_khau,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ctk.CTkButton(
            cac_nut_tk, text="Đăng xuất", height=28, fg_color="#B91C1C",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 11),
            hover_color="#991B1B", command=self._dang_xuat,
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # --- Vùng bên phải: tiêu đề trang + nội dung ---------------------
        ben_phai = ctk.CTkFrame(self, fg_color=cau_hinh.MAU_NEN, corner_radius=0)
        ben_phai.grid(row=0, column=1, sticky="nsew")
        ben_phai.columnconfigure(0, weight=1)
        ben_phai.rowconfigure(1, weight=1)

        thanh_tieu_de = ctk.CTkFrame(ben_phai, fg_color=cau_hinh.MAU_THE, corner_radius=0, height=64)
        thanh_tieu_de.grid(row=0, column=0, sticky="ew")
        thanh_tieu_de.columnconfigure(0, weight=1)
        self._tieu_de_trang = ctk.CTkLabel(
            thanh_tieu_de, text="", text_color=cau_hinh.MAU_CHINH, anchor="w",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 18, "bold"),
        )
        self._tieu_de_trang.grid(row=0, column=0, sticky="w", padx=20, pady=(10, 0))
        self._mo_ta_trang = ctk.CTkLabel(
            thanh_tieu_de, text="", text_color=cau_hinh.MAU_NHAT, anchor="w",
            font=ctk.CTkFont(cau_hinh.HO_CHU, 12),
        )
        self._mo_ta_trang.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 10))
        ctk.CTkButton(
            thanh_tieu_de, text="⟳  Làm mới (F5)", width=130, height=32,
            fg_color=cau_hinh.MAU_CHINH_NHAT, hover_color=cau_hinh.MAU_CHINH,
            command=self.lam_moi_tat_ca,
        ).grid(row=0, column=1, rowspan=2, padx=20)

        noi_dung = ttk.Frame(ben_phai, padding=(10, 8, 10, 4))
        noi_dung.grid(row=1, column=0, sticky="nsew")
        noi_dung.columnconfigure(0, weight=1)
        noi_dung.rowconfigure(0, weight=1)

        self.frames = {}
        self._da_lam_moi: dict[str, int] = {}  # tab → số lần ghi dữ liệu lúc nạp gần nhất
        self._nut_nav: dict[str, ctk.CTkButton] = {}
        self._khung_hien_tai = ""
        cac_trang = [
            ("Vị trí", "▤", KhungViTri, "Quản lý vị trí tuyển dụng và yêu cầu kỹ năng"),
            ("Ứng viên", "☺", KhungUngVien, "Tiếp nhận hồ sơ và thông tin ứng viên"),
            ("Pipeline", "☰", KhungTienTrinh, "Theo dõi ứng viên qua từng vòng tuyển dụng"),
            ("Phỏng vấn", "◷", KhungPhongVan, "Lập lịch phỏng vấn và nhập đánh giá"),
            ("Thống kê", "▦", KhungThongKe, "Funnel tuyển dụng, nguồn ứng viên và tỷ lệ đạt"),
        ]
        if self.ngu_can.co_quyen("user.manage"):
            cac_trang.append(("Quản trị", "⚙", KhungQuanTri, "Tài khoản, sao lưu và nhật ký hoạt động"))

        self._mo_ta: dict[str, str] = {}
        for index, (label, bieu_tuong, khung_class, mo_ta) in enumerate(cac_trang):
            khung = khung_class(noi_dung, self)
            khung.grid(row=0, column=0, sticky="nsew")
            self.frames[label] = khung
            self._mo_ta[label] = mo_ta
            nut = ctk.CTkButton(
                menu_nav, text=f"  {bieu_tuong}   {label}", anchor="w", height=40,
                corner_radius=10, fg_color="transparent", text_color="#CBD5E1",
                hover_color=cau_hinh.MAU_THANH_BEN_HOVER,
                font=ctk.CTkFont(cau_hinh.HO_CHU, 13),
                command=lambda ten=label: self.hien_tab(ten),
            )
            nut.grid(row=index, column=0, sticky="ew", pady=2)
            self._nut_nav[label] = nut

        # --- Thanh trạng thái -------------------------------------------
        trang_thai = ctk.CTkFrame(ben_phai, fg_color="#E2E8F0", corner_radius=0, height=28)
        trang_thai.grid(row=2, column=0, sticky="ew")
        trang_thai.columnconfigure(1, weight=1)
        phong_nho = ctk.CTkFont(cau_hinh.HO_CHU, 11)
        self._trang_thai_nguoi_dung = ctk.CTkLabel(trang_thai, text="", font=phong_nho, text_color="#334155")
        self._trang_thai_nguoi_dung.grid(row=0, column=0, sticky="w", padx=12)
        self._trang_thai_so_luong = ctk.CTkLabel(trang_thai, text="", font=phong_nho, text_color="#334155")
        self._trang_thai_so_luong.grid(row=0, column=1, sticky="w", padx=16)
        self._trang_thai_ngay = ctk.CTkLabel(
            trang_thai, text=date.today().strftime("%d/%m/%Y"), font=phong_nho, text_color="#334155"
        )
        self._trang_thai_ngay.grid(row=0, column=2, sticky="e", padx=12)

        self._chon_trang(cac_trang[0][0])

    def _chon_trang(self, label: str) -> None:
        """Hiện trang ``label`` lên trên và tô sáng nút tương ứng trên sidebar."""
        truoc = getattr(self, "_khung_hien_tai", None)
        self._khung_hien_tai = label
        self.frames[label].tkraise()
        self._tieu_de_trang.configure(text=label)
        self._mo_ta_trang.configure(text=self._mo_ta[label])
        # chỉ vẽ lại 2 nút đổi màu (vẽ lại cả thanh bên làm chậm mỗi lần chuyển tab)
        for ten in {truoc, label} & self._nut_nav.keys():
            dang_chon = ten == label
            self._nut_nav[ten].configure(
                fg_color=cau_hinh.MAU_CHINH_NHAT if dang_chon else "transparent",
                text_color="white" if dang_chon else "#CBD5E1",
            )

    # ------------------------------------------------------------------
    # Trạng thái & điều hướng
    # ------------------------------------------------------------------
    def _lam_moi_statusbar(self) -> None:
        nguoi_dung = self.ngu_can.nguoi_dung
        if nguoi_dung is None:
            return
        self._trang_thai_nguoi_dung.configure(
            text=f"Người dùng: {nguoi_dung.ten_dang_nhap} ({nguoi_dung.nhan_vai_tro})"
        )
        self._trang_thai_so_luong.configure(
            text=(
                f"Ứng viên: {len(self.ngu_can.cac_ung_vien)}  |  "
                f"Vị trí: {len(self.ngu_can.cac_vi_tri)}  |  "
                f"Hồ sơ: {len(self.ngu_can.cac_ho_so)}  |  "
                f"Lịch PV: {len(self.ngu_can.cac_phong_van)}"
            )
        )
        # Nhắc lịch phỏng vấn hôm nay (theo phạm vi người dùng) ngay trên menu.
        so_hom_nay = len(self.ngu_can.cac_phong_van.hom_nay())
        nut = self._nut_nav.get("Phỏng vấn")
        if nut is not None:
            nut.configure(text="  ◷   Phỏng vấn" + (f"   • {so_hom_nay} hôm nay" if so_hom_nay else ""))

    def dat_trang_thai(self, thong_bao: str) -> None:
        self._trang_thai_ngay.configure(text=thong_bao)

    def hien_tab(self, label: str) -> None:
        khung = self.frames.get(label)
        if khung is None:
            messagebox.showwarning(
                "Không đủ quyền", f"Bạn không có quyền truy cập tab “{label}”.", parent=self
            )
            return
        if label == getattr(self, "_khung_hien_tai", None) and self._da_lam_moi.get(label) == KhoDuLieuJson.so_lan_ghi:
            return
        self._chon_trang(label)
        self.update_idletasks()  # đổi trang ngay khi bấm, rồi mới nạp dữ liệu
        # dữ liệu không đổi từ lần hiện trước thì khỏi nạp lại: chuyển tab gần như tức thì
        if self._da_lam_moi.get(label) != KhoDuLieuJson.so_lan_ghi:
            khung.on_hien()
            self._da_lam_moi[label] = KhoDuLieuJson.so_lan_ghi

    def mo_lich_cho(self, ho_so_id: str) -> None:
        """Chuyển sang tab Phỏng vấn và chọn sẵn hồ sơ."""
        khung = self.frames.get("Phỏng vấn")
        if khung is None:
            return
        self._chon_trang("Phỏng vấn")
        khung.on_hien()
        khung.chon_san_ho_so(ho_so_id)

    def lam_moi_tat_ca(self) -> None:
        """Đọc lại dữ liệu từ đĩa rồi làm mới toàn bộ các tab đang có.

        Cần thiết vì hồ sơ có thể được nộp từ cổng ứng tuyển ở một tiến trình khác.
        """
        try:
            self.ngu_can.tai_lai_tat_ca(giu_phien=True)
            self.ngu_can.lam_moi_derivative()
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không làm mới được dữ liệu")
            return
        for khung in self.frames.values():
            if hasattr(khung, "lam_moi"):
                khung.lam_moi()
        self._da_lam_moi = {ten: KhoDuLieuJson.so_lan_ghi for ten in self.frames}
        self._lam_moi_statusbar()

    # ------------------------------------------------------------------
    # Hành động menu
    # ------------------------------------------------------------------
    def _xuat(self, kind: str, vi_tri_id: str = "") -> None:
        try:
            if kind == "csv":
                path = self.ngu_can.cac_bao_cao.xuat_ung_vien_csv(vi_tri_id)
            elif kind == "pipeline":
                path = self.ngu_can.cac_bao_cao.xuat_tien_trinh_csv(vi_tri_id)
            elif kind == "json":
                path = self.ngu_can.cac_bao_cao.xuat_json(vi_tri_id)
            elif kind == "txt":
                path = self.ngu_can.cac_bao_cao.xuat_tom_tat_txt(vi_tri_id)
            else:
                paths = self.ngu_can.cac_bao_cao.xuat_tat_ca(vi_tri_id)
                path = "\n".join(paths)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không xuất được báo cáo")
            return
        showinfo(self, f"Đã xuất báo cáo:\n{path}")

    def _sao_luu_now(self) -> None:
        try:
            path = self.ngu_can.sao_luu.tao_ban_sao_luu()
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không sao lưu được")
            return
        khung_quan_tri = self.frames.get("Quản trị")
        if khung_quan_tri is not None:
            khung_quan_tri.lam_moi()
        showinfo(self, f"Đã sao lưu dữ liệu:\n{path}")

    def _tao_mau(self) -> None:
        count = simpledialog.askinteger(
            "Sinh dữ liệu mẫu",
            "Số ứng viên cần sinh (1–200):",
            parent=self, initialvalue=40, minvalue=1, maxvalue=200,
        )
        if count is None:
            return
        dat_lai = messagebox.askyesno(
            "Sinh dữ liệu mẫu",
            "Xóa toàn bộ vị trí/ứng viên/hồ sơ hiện có trước khi sinh dữ liệu mới?",
            parent=self,
        )
        try:
            tom_tat = self.ngu_can.sample.tao(count, dat_lai=dat_lai)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không sinh được dữ liệu mẫu")
            return
        self.lam_moi_tat_ca()
        showinfo(
            self,
            "Đã sinh dữ liệu mẫu:\n"
            f"• {tom_tat['positions']} vị trí\n"
            f"• {tom_tat['candidates']} ứng viên\n"
            f"• {tom_tat['applications']} hồ sơ\n"
            f"• {tom_tat['interviews']} lịch phỏng vấn\n\n"
            "Tài khoản demo: hr01 / Demo@12345",
        )

    def _mo_cong(self) -> None:
        """Mở cổng ứng tuyển để xem/nộp thử hồ sơ như người ứng tuyển."""
        hop_thoai = CuaSoUngTuyen(self, self.ngu_can, on_da_nop=self.lam_moi_tat_ca)
        self.wait_window(hop_thoai)

    def _mo_nhap(self) -> None:
        hop_thoai = HopThoaiNhapCongViec(self, self.ngu_can)
        self.wait_window(hop_thoai)
        if hop_thoai.da_nhap_dem:
            self.lam_moi_tat_ca()

    def _doi_mat_khau(self) -> None:
        HopThoaiDoiMatKhau(self, self.ngu_can)
        self._lam_moi_statusbar()

    def _hien_he_thong_thong_tin(self) -> None:
        info = dinh_dang_thong_tin_he_thong()
        messagebox.showinfo(
            "Thông tin hệ thống",
            f"{cau_hinh.TIEU_DE_UNG_DUNG} – phiên bản {cau_hinh.PHIEN_BAN_UNG_DUNG}\n\n{info}",
            parent=self,
        )

    def _hien_help(self) -> None:
        messagebox.showinfo(
            "Hướng dẫn sử dụng",
            "1. Tab Vị trí: thêm/sửa vị trí và yêu cầu kỹ năng.\n"
            "2. Tab Ứng viên: tiếp nhận hồ sơ, chọn vị trí ứng tuyển, đính kèm và mở CV.\n"
            "3. Tab Pipeline: theo dõi và chuyển vòng, loại hoặc xóa hồ sơ, mở CV.\n"
            "4. Tab Phỏng vấn: đặt lịch và nhập đánh giá từng vòng.\n"
            "5. Tab Thống kê: xem funnel và nguồn ứng viên, xuất báo cáo.\n\n"
            "Phím tắt: F5 làm mới, Ctrl+Q thoát, Ctrl+F tìm ứng viên.\n"
            "Double-click để xem chi tiết dòng đang chọn.\n\n"
            "Phân quyền:\n"
            "• Quản trị viên: lập vị trí và giao cho nhân viên phụ trách, xem toàn bộ\n"
            "  dữ liệu và thống kê, xóa dữ liệu, quản lý tài khoản, sao lưu/khôi phục.\n"
            "• Nhân viên tuyển dụng: chỉ thấy vị trí được giao cùng hồ sơ thuộc vị trí đó;\n"
            "  tiếp nhận và xóa hồ sơ, chuyển vòng, đặt lịch và đánh giá phỏng vấn.",
            parent=self,
        )

    def _hien_about(self) -> None:
        messagebox.showinfo(f"Giới thiệu – {cau_hinh.TIEU_DE_UNG_DUNG}", self.ngu_can.van_ban_gioi_thieu(), parent=self)

    # ------------------------------------------------------------------
    def _maybe_bat_buoc_mat_khau_doi(self) -> None:
        nguoi_dung = self.ngu_can.nguoi_dung
        if nguoi_dung is not None and nguoi_dung.phai_doi_mat_khau:
            HopThoaiDoiMatKhau(self, self.ngu_can, forced=True)
            if self.ngu_can.nguoi_dung is not None:
                self._tieu_de_nguoi_dung.configure(text=self.ngu_can.nguoi_dung.ho_ten)

    def _dang_xuat(self) -> None:
        if not messagebox.askyesno("Đăng xuất", "Bạn có chắc muốn đăng xuất?", parent=self):
            return
        self.ngu_can.xac_thuc.dang_xuat()
        self.dang_xuat_requested = True
        self.destroy()

    def destroy(self) -> None:
        huy_hen_gio_va_dong(self)
        super().destroy()

    def _on_close(self) -> None:
        if not messagebox.askyesno("Thoát", "Thoát khỏi chương trình?", parent=self):
            return
        if self.ngu_can.nguoi_dung is not None:
            self.ngu_can.xac_thuc.dang_xuat()
        self.dang_xuat_requested = False
        self.destroy()

    # ------------------------------------------------------------------
    def _handle_exception(self, exc_loai, exc_gia_tri, exc_traceback) -> None:
        """Bắt lỗi trong callback Tkinter để không thoát đột ngột."""
        if issubclass(exc_loai, KeyboardInterrupt):
            self.destroy()
            return
        chi_tiet = "".join(traceback.format_exception(exc_loai, exc_gia_tri, exc_traceback))
        self._nhat_ky.error("Lỗi giao diện:\n%s", chi_tiet)
        if isinstance(exc_gia_tri, LoiTuyenDung):
            hien_loi(self, exc_gia_tri)
        else:
            messagebox.showerror(
                "Lỗi không mong muốn",
                f"Đã xảy ra lỗi: {exc_gia_tri}\n\nChi tiết được ghi vào data/logs/activity.log.\n"
                "Chương trình vẫn tiếp tục chạy.",
                parent=self,
            )
