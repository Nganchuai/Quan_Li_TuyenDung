"""``AppContext`` – khởi tạo và giữ các Manager/Service dùng chung cho giao diện."""

from __future__ import annotations

import cau_hinh
from managers.quan_li_ho_so import QuanLiHoSo
from managers.quan_li_xac_thuc import QuanLiXacThuc
from managers.quan_li_ung_vien import QuanLiUngVien
from managers.quan_li_phong_van import QuanLiPhongVan
from managers.quan_li_vi_tri import QuanLiViTri
from managers.quan_li_thong_ke import QuanLiThongKe
from services.cong_ung_tuyen import CongUngTuyen
from services.dich_vu_nhap_cong_viec import DichVuNhapCongViec
from services.dich_vu_bao_cao import DichVuBaoCao
from services.tao_du_lieu_mau import TaoDuLieuMau
from storage.dich_vu_sao_luu import DichVuSaoLuu
from storage.kho_du_lieu_json import KhoDuLieuJson
from utils.nhat_ky import lay_logger, ghi_nhat_ky, setup_logging


class NguCanhUngDung:
    """Nơi duy nhất nối tầng lưu trữ – nghiệp vụ – dịch vụ."""

    def __init__(self, thu_muc_du_lieu: str | None = None) -> None:
        if thu_muc_du_lieu:
            cau_hinh.ap_dung_thu_muc_du_lieu(thu_muc_du_lieu)
        cau_hinh.dam_bao_thu_muc()
        setup_logging()
        self._nhat_ky = lay_logger("ngu_canh")
        self.thong_tin_chay_dau: tuple[str, str] | None = None

        # --- Tầng lưu trữ + quản lý -------------------------------------
        self.xac_thuc = QuanLiXacThuc(KhoDuLieuJson(cau_hinh.TEP_NGUOI_DUNG, "users.json"))
        self.cac_vi_tri = QuanLiViTri(
            KhoDuLieuJson(cau_hinh.TEP_VI_TRI, "positions.json"), self.xac_thuc
        )
        self.cac_ung_vien = QuanLiUngVien(
            KhoDuLieuJson(cau_hinh.TEP_UNG_VIEN, "candidates.json"), self.xac_thuc
        )
        self.cac_ho_so = QuanLiHoSo(
            KhoDuLieuJson(cau_hinh.TEP_HO_SO, "applications.json"),
            self.xac_thuc,
            quan_li_ung_vien=self.cac_ung_vien,
            quan_li_vi_tri=self.cac_vi_tri,
        )
        self.cac_phong_van = QuanLiPhongVan(
            KhoDuLieuJson(cau_hinh.TEP_PHONG_VAN, "interviews.json"),
            self.xac_thuc,
            quan_li_ho_so=self.cac_ho_so,
        )

        self.cac_vi_tri.gan_quan_li_ho_so(self.cac_ho_so)
        self.xac_thuc.gan_quan_li_vi_tri(self.cac_vi_tri)
        self.cac_ung_vien.gan_quan_li_ho_so(self.cac_ho_so)
        self.cac_ho_so.gan_quan_li_phong_van(self.cac_phong_van)

        # --- Dịch vụ -----------------------------------------------------
        self.thong_ke = QuanLiThongKe(
            self.cac_ho_so, self.cac_ung_vien, self.cac_vi_tri, self.cac_phong_van
        )
        self.cac_bao_cao = DichVuBaoCao(
            self.cac_ung_vien, self.cac_ho_so, self.cac_vi_tri, self.thong_ke
        )
        self.sao_luu = DichVuSaoLuu(cau_hinh.THU_MUC_DU_LIEU, cau_hinh.THU_MUC_SAO_LUU)
        self.sample = TaoDuLieuMau(
            self.cac_vi_tri, self.cac_ung_vien, self.cac_ho_so, self.cac_phong_van, self.xac_thuc
        )
        self.importer = DichVuNhapCongViec(
            KhoDuLieuJson(cau_hinh.TEP_CONG_VIEC_CRAWL, "crawled_jobs.json"),
            cau_hinh.TEP_CONG_VIEC_OFFLINE,
        )
        self.cong = CongUngTuyen(
            self.cac_ung_vien, self.cac_ho_so, self.cac_vi_tri
        )

        # --- Chuẩn bị dữ liệu lần đầu ------------------------------------
        self.thong_tin_chay_dau = self.xac_thuc.dam_bao_quan_tri_mac_dinh()
        self.cac_vi_tri.dong_het_han()
        self.importer.dam_bao_du_lieu_offline()

    # ------------------------------------------------------------------
    @property
    def nguoi_dung(self):
        return self.xac_thuc.nguoi_dung_hien_tai

    def co_quyen(self, quyen: str) -> bool:
        return self.xac_thuc.co_quyen(quyen)

    def tai_lai_tat_ca(self, giu_phien: bool = True) -> None:
        """Nạp lại toàn bộ dữ liệu từ file (sau khi khôi phục bản sao lưu)."""
        ten_dang_nhap = getattr(self.nguoi_dung, "ten_dang_nhap", None)
        self.xac_thuc.tai_lai()
        self.cac_vi_tri.tai_lai()
        self.cac_ung_vien.tai_lai()
        self.cac_ho_so.tai_lai()
        self.cac_phong_van.tai_lai()

        if giu_phien and ten_dang_nhap:
            nguoi_dung = self.xac_thuc.tim(ten_dang_nhap)
            if nguoi_dung is not None and nguoi_dung.hoat_dong:
                self.xac_thuc._hien_tai_nguoi_dung = nguoi_dung
            else:
                self.xac_thuc._hien_tai_nguoi_dung = None
        ghi_nhat_ky("system", "NẠP LẠI DỮ LIỆU")
        self._nhat_ky.info("Đã nạp lại toàn bộ dữ liệu")

    def lam_moi_derivative(self) -> None:
        """Cập nhật trạng thái suy ra (vị trí quá hạn) sau khi sửa dữ liệu."""
        self.cac_vi_tri.dong_het_han()

    def van_ban_gioi_thieu(self) -> str:
        return (
            "HỆ THỐNG QUẢN LÝ TUYỂN DỤNG\n"
            f"Phiên bản {cau_hinh.PHIEN_BAN_UNG_DUNG}\n\n"
            "Ứng dụng desktop viết bằng Python + Tkinter, lưu dữ liệu JSON.\n"
            "Chức năng: quản lý vị trí, ứng viên, pipeline, lịch phỏng vấn,\n"
            "đánh giá, thống kê funnel và xuất báo cáo.\n\n"
            "Học phần Lập trình Python – Bộ môn KHDL & TTNT."
        )
