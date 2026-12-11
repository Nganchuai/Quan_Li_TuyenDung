"""Tab **Thống kê** – funnel Canvas, thống kê nguồn và xuất báo cáo (F08, F09, F10)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import cau_hinh
from ui.dung_chung import hien_loi, showinfo
from ui.widgets.bang import BangDuLieu
from ui.widgets.bieu_do import BieuDoPhieu, BieuDoNguon
from ui.widgets.o_nhap_co_nhan import ONgayCoNhan
from utils.ngoai_le import LoiTuyenDung
from utils.kiem_tra_du_lieu import dinh_dang_phan_tram

TAT_CA_VI_TRI = "Tất cả vị trí"


class KhungThongKe(ttk.Frame):
    """Bảng điều khiển thống kê: phễu tuyển dụng + nguồn ứng viên."""

    def __init__(self, master, ung_dung) -> None:
        super().__init__(master, padding=cau_hinh.KHOANG_CACH)
        self.ung_dung = ung_dung
        self.ngu_can = ung_dung.ngu_can
        self._vars: dict[str, tk.StringVar] = {}
        self._build()
        self.lam_moi()

    # ------------------------------------------------------------------
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=3)
        self.rowconfigure(2, weight=0)  # biểu đồ nguồn cao cố định, phần dư dành cho funnel + số liệu

        thanh_loc = ttk.Frame(self)
        thanh_loc.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        thanh_loc.columnconfigure(5, weight=1)

        ttk.Label(thanh_loc, text="Vị trí:").grid(row=0, column=0, padx=(0, 4))
        self.bien_vi_tri = tk.StringVar(value=TAT_CA_VI_TRI)
        self.hop_chon_vi_tri = ttk.Combobox(
            thanh_loc, textvariable=self.bien_vi_tri, width=28, state="readonly",
            values=[TAT_CA_VI_TRI],
        )
        self.hop_chon_vi_tri.grid(row=0, column=1, padx=(0, 10))

        self.from_truong = ONgayCoNhan(thanh_loc, "Từ ngày")
        self.from_truong.grid(row=0, column=2, padx=(0, 6))
        self.to_truong = ONgayCoNhan(thanh_loc, "Đến ngày")
        self.to_truong.grid(row=0, column=3, padx=(0, 8))
        ttk.Button(
            thanh_loc, text="Thống kê", style="Accent.TButton", command=self.lam_moi
        ).grid(row=0, column=4)

        thanh_xuat = ttk.Frame(thanh_loc)
        thanh_xuat.grid(row=0, column=5, sticky="e")
        ttk.Button(thanh_xuat, text="Xuất CSV", command=lambda: self._xuat("csv")).grid(
            row=0, column=0, padx=2
        )
        ttk.Button(thanh_xuat, text="Xuất JSON", command=lambda: self._xuat("json")).grid(
            row=0, column=1, padx=2
        )
        ttk.Button(thanh_xuat, text="Xuất TXT", command=lambda: self._xuat("txt")).grid(
            row=0, column=2, padx=2
        )

        main = ttk.Frame(self)
        main.grid(row=1, column=0, sticky="nsew")
        main.columnconfigure(0, weight=3, uniform="cot")
        main.columnconfigure(1, weight=2, uniform="cot")
        main.rowconfigure(0, weight=1)

        pham_vi = self.ngu_can.xac_thuc.ten_pham_vi()
        phieu_box = ttk.LabelFrame(
            main,
            text=("Funnel tuyển dụng – toàn hệ thống" if pham_vi is None
                  else "Funnel tuyển dụng – các vị trí được giao cho bạn"),
            padding=6,
        )
        phieu_box.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        phieu_box.columnconfigure(0, weight=1)
        phieu_box.rowconfigure(0, weight=1)
        self.phieu_canvas = BieuDoPhieu(phieu_box)
        self.phieu_canvas.grid(row=0, column=0, sticky="nsew")

        tom_tat_box = ttk.LabelFrame(main, text="Số liệu tổng hợp", padding=10)
        tom_tat_box.grid(row=0, column=1, sticky="nsew")
        tom_tat_box.columnconfigure(1, weight=1)

        cac_dong = [
            ("total_applications", "Tổng hồ sơ"),
            ("hired", "Đã tuyển"),
            ("hire_rate", "Tỷ lệ đạt"),
            ("in_progress", "Đang xử lý"),
            ("rejected", "Bị loại"),
            ("open_positions", "Vị trí đang tuyển"),
            ("total_candidates", "Tổng ứng viên"),
            ("interviews", "Buổi phỏng vấn"),
            ("average_score", "Điểm trung bình"),
            ("round_rate", "Tỷ lệ đạt vòng PV"),
            ("best_source", "Nguồn tốt nhất"),
            ("period", "Khoảng thời gian"),
        ]
        for index, (khoa, label) in enumerate(cac_dong):
            # Chữ cỡ 9 để đủ 12 dòng ở kích thước cửa sổ mặc định.
            ttk.Label(tom_tat_box, text=label, font=(cau_hinh.HO_CHU, 9)).grid(
                row=index, column=0, sticky="w", pady=1
            )
            bien = tk.StringVar(value="—")
            self._vars[khoa] = bien
            ttk.Label(
                tom_tat_box, textvariable=bien, style="Section.TLabel", anchor="e",
                font=(cau_hinh.HO_CHU, 9, "bold"),
            ).grid(row=index, column=1, sticky="e", pady=1)

        nguon_box = ttk.LabelFrame(
            self, text="Số ứng viên và tỷ lệ đạt theo nguồn", padding=6
        )
        nguon_box.grid(row=2, column=0, sticky="nsew", pady=(6, 0))
        nguon_box.columnconfigure(0, weight=1)
        nguon_box.rowconfigure(0, weight=1)
        self.nguon_canvas = BieuDoNguon(nguon_box, height=95)
        self.nguon_canvas.grid(row=0, column=0, sticky="nsew")

        # Chỉ Quản trị viên (xem toàn hệ thống) mới thấy tiến độ từng nhân viên.
        self.bang_nhan_vien = None
        if self.ngu_can.xac_thuc.ten_pham_vi() is None:
            phieu_box.grid_configure(rowspan=2)
            nv_box = ttk.LabelFrame(main, text="Tiến độ theo nhân viên tuyển dụng", padding=6)
            nv_box.grid(row=1, column=1, sticky="nsew", pady=(6, 0))
            nv_box.columnconfigure(0, weight=1)
            nv_box.rowconfigure(0, weight=1)
            self.bang_nhan_vien = BangDuLieu(nv_box, [
                ("name", "Nhân viên", 70), ("positions", "Vị trí", 50),
                ("in_progress", "Đang xử lý", 80), ("hired", "Tuyển/cần", 80),
                ("upcoming", "PV 7 ngày", 80),
            ], height=2)
            self.bang_nhan_vien.grid(row=0, column=0, sticky="nsew")

    # ------------------------------------------------------------------
    def on_hien(self) -> None:
        self.lam_moi()

    def _vi_tri_id(self) -> str:
        gia_tri = self.bien_vi_tri.get()
        if gia_tri == TAT_CA_VI_TRI or "–" not in gia_tri:
            return ""
        return gia_tri.split("–", 1)[0].strip()

    def lam_moi(self) -> None:
        """Tính lại toàn bộ số liệu theo bộ lọc."""
        cac_tuy_chon = [
            f"{vi_tri.id} – {vi_tri.title}"
            for vi_tri in sorted(self.ngu_can.cac_vi_tri.items, key=lambda muc: muc.id)
        ]
        self.hop_chon_vi_tri.configure(values=[TAT_CA_VI_TRI, *cac_tuy_chon])

        vi_tri_id = self._vi_tri_id()
        ngay_from = self.from_truong.get() or None
        ngay_to = self.to_truong.get() or None
        try:
            phieu = self.ngu_can.thong_ke.phieu(vi_tri_id, ngay_from, ngay_to)
            tom_tat = self.ngu_can.thong_ke.tom_tat(vi_tri_id, ngay_from, ngay_to)
            cac_nguon = self.ngu_can.thong_ke.thong_ke_nguon(vi_tri_id, ngay_from, ngay_to)
            rounds = self.ngu_can.thong_ke.thong_ke_vong(vi_tri_id)
        except LoiTuyenDung as exc:
            hien_loi(self, exc)
            return

        if self.bang_nhan_vien is not None:
            self.bang_nhan_vien.clear()
            for dong in self.ngu_can.thong_ke.tien_do_nhan_vien(
                self.ngu_can.xac_thuc.cac_nhan_vien_tuyen_dung()
            ):
                self.bang_nhan_vien.insert((
                    dong["username"], dong["positions"],
                    dong["in_progress"], f"{dong['hired']}/{dong['target']}", dong["upcoming"],
                ), iid=dong["username"])

        self.phieu_canvas.dat_du_lieu(phieu)
        self.nguon_canvas.dat_du_lieu(cac_nguon)

        best_nguon = tom_tat.get("best_source")
        best_van_ban = (
            f"{best_nguon['source']} ({best_nguon['rate']:.0f}%)"
            if best_nguon else "—"
        )
        trung_binh = tom_tat.get("average_score")
        self._vars["total_applications"].set(str(tom_tat["total_applications"]))
        self._vars["hired"].set(str(tom_tat["hired"]))
        self._vars["hire_rate"].set(dinh_dang_phan_tram(tom_tat["hire_rate"]))
        self._vars["in_progress"].set(str(tom_tat["in_progress"]))
        self._vars["rejected"].set(str(tom_tat["rejected"]))
        self._vars["open_positions"].set(
            f"{tom_tat['open_positions']}/{tom_tat['total_positions']}"
        )
        self._vars["total_candidates"].set(str(tom_tat["total_candidates"]))
        self._vars["interviews"].set(
            f"{tom_tat['done_interviews']}/{tom_tat['total_interviews']} đã xong"
        )
        self._vars["average_score"].set(
            f"{trung_binh:.1f}/10" if trung_binh is not None else "—"
        )
        self._vars["round_rate"].set(
            f"{rounds['rate']:.1f}% ({rounds['passed']}/{rounds['total']})"
        )
        self._vars["best_source"].set(best_van_ban)
        self._vars["period"].set(
            self.ngu_can.thong_ke.nhan_ky_hien_tai(ngay_from, ngay_to)
        )

    # ------------------------------------------------------------------
    def _xuat(self, kind: str) -> None:
        vi_tri_id = self._vi_tri_id()
        ngay_from = self.from_truong.get() or None
        ngay_to = self.to_truong.get() or None
        try:
            if kind == "csv":
                path = self.ngu_can.cac_bao_cao.xuat_ung_vien_csv(vi_tri_id)
            elif kind == "json":
                path = self.ngu_can.cac_bao_cao.xuat_json(vi_tri_id, ngay_from, ngay_to)
            else:
                path = self.ngu_can.cac_bao_cao.xuat_tom_tat_txt(vi_tri_id, ngay_from, ngay_to)
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không xuất được báo cáo")
            return
        showinfo(self, f"Đã xuất báo cáo:\n{path}")
