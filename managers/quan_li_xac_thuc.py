"""``AuthManager`` – đăng ký, đăng nhập, đổi mật khẩu, phân quyền."""

from __future__ import annotations

import os
from datetime import datetime, timedelta

import cau_hinh
from hang_so import (
    POSITION_STATUS,
    DEFAULT_ADMIN_USERNAME,
    DEMO_PASSWORD,
    NHAN_VIEN_MAU,
    PERMISSION_USER_MANAGE,
    QUYEN_XEM_TAT_CA,
    ROLES,
    ROLE_LABELS,
)
from managers.quan_li_co_so import QuanLiCoSo
from models.nguoi_dung import NguoiDungQuanTri, NguoiDungTuyenDung, NguoiDung
from utils import bao_mat
from utils.ngoai_le import (
    LoiNghiepVu,
    LoiTrungLap,
    LoiKhongTimThay,
    TuChoiQuyen,
    LoiKiemTra,
)
from utils.nhat_ky import lay_logger, ghi_nhat_ky
from utils.kiem_tra_du_lieu import kiem_tra_ho_ten, kiem_tra_ten_dang_nhap


class QuanLiXacThuc(QuanLiCoSo):
    """Quản lý tài khoản và phiên đăng nhập hiện tại."""

    MO_HINH = NguoiDung
    TIEN_TO_MA = "USR"
    NHAN_THUC_THE = "tài khoản"
    QUYEN_TAO = None  # đăng ký công khai, không cần quyền
    QUYEN_SUA = PERMISSION_USER_MANAGE
    QUYEN_XOA = PERMISSION_USER_MANAGE

    def __init__(self, kho) -> None:
        super().__init__(kho, xac_thuc=None)
        self._hien_tai_nguoi_dung: NguoiDung | None = None
        self._that_bai_cac_lan_thu: dict[str, int] = {}
        self._da_khoa_until: dict[str, datetime] = {}
        self._nhat_ky = lay_logger("auth")

    def chuan_hoa_id(self, ma_thuc_the: str) -> str:
        return (ma_thuc_the or "").strip().lower()

    # ------------------------------------------------------------------
    @property
    def nguoi_dung_hien_tai(self) -> NguoiDung | None:
        return self._hien_tai_nguoi_dung

    def co_quyen(self, quyen: str) -> bool:
        return bool(self._hien_tai_nguoi_dung and self._hien_tai_nguoi_dung.co_quyen(quyen))

    def ten_pham_vi(self) -> str | None:
        """Nhân viên → tên đăng nhập (chỉ xem phần được giao); admin/chưa đăng nhập → ``None``."""
        nguoi_dung = self._hien_tai_nguoi_dung
        if nguoi_dung is None or nguoi_dung.co_quyen(QUYEN_XEM_TAT_CA):
            return None
        return nguoi_dung.ten_dang_nhap

    def cac_nhan_vien_tuyen_dung(self) -> list[NguoiDung]:
        """Tài khoản nhân viên đang hoạt động – dùng để giao vị trí."""
        return [muc for muc in self._cac_muc if not muc.la_quan_tri and muc.hoat_dong]

    def yeu_cau(self, quyen: str) -> None:
        if self._hien_tai_nguoi_dung is None:
            raise TuChoiQuyen("Vui lòng đăng nhập để thực hiện thao tác này.")
        if not self._hien_tai_nguoi_dung.co_quyen(quyen):
            raise TuChoiQuyen(
                f"Tài khoản “{self._hien_tai_nguoi_dung.ten_dang_nhap}” "
                f"({self._hien_tai_nguoi_dung.nhan_vai_tro}) không có quyền thực hiện thao tác này."
            )

    # ------------------------------------------------------------------
    def dam_bao_quan_tri_mac_dinh(self) -> tuple[str, str] | None:
        """Tạo tài khoản admin ở lần chạy đầu với mật khẩu ngẫu nhiên.

        Mật khẩu được ghi ra ``data/FIRST_RUN_ADMIN.txt`` (không nằm trong mã nguồn)
        và người dùng được yêu cầu đổi mật khẩu ngay sau khi đăng nhập.
        """
        if any(nguoi_dung.la_quan_tri for nguoi_dung in self._cac_muc):
            return None

        mat_khau = bao_mat.tao_mat_khau(12)
        quan_tri = NguoiDungQuanTri(
            ten_dang_nhap=DEFAULT_ADMIN_USERNAME,
            ho_ten="Quản trị hệ thống",
            phai_doi_mat_khau=True,
        )
        quan_tri.dat_mat_khau(mat_khau, yeu_cau_doi=True)
        self._cac_muc.append(quan_tri)
        self._luu()

        try:
            os.makedirs(os.path.dirname(cau_hinh.TEP_MAT_KHAU_QUAN_TRI), exist_ok=True)
            with open(cau_hinh.TEP_MAT_KHAU_QUAN_TRI, "w", encoding="utf-8") as handle:
                handle.write(
                    "TÀI KHOẢN QUẢN TRỊ ĐƯỢC TẠO TỰ ĐỘNG\n"
                    "=================================\n"
                    f"Tên đăng nhập: {DEFAULT_ADMIN_USERNAME}\n"
                    f"Mật khẩu tạm thời: {mat_khau}\n\n"
                    "Hãy đăng nhập và đổi mật khẩu ngay, sau đó xóa file này.\n"
                )
        except OSError as exc:  # pragma: no cover
            self._nhat_ky.warning("Không ghi được file mật khẩu tạm: %s", exc)

        ghi_nhat_ky("system", "KHỞI TẠO", f"Tạo tài khoản admin mặc định ({DEFAULT_ADMIN_USERNAME})")
        self._nhat_ky.info("Đã tạo tài khoản admin mặc định, mật khẩu xem tại %s",
                          cau_hinh.TEP_MAT_KHAU_QUAN_TRI)
        return DEFAULT_ADMIN_USERNAME, mat_khau

    # ------------------------------------------------------------------
    def dang_nhap(self, ten_dang_nhap: str, mat_khau: str) -> NguoiDung:
        """Đăng nhập; trả về người dùng và lưu phiên hiện tại."""
        ten_dang_nhap = self.chuan_hoa_id(ten_dang_nhap)
        if not ten_dang_nhap:
            raise LoiKiemTra("Vui lòng nhập tên đăng nhập.")
        if not mat_khau:
            raise LoiKiemTra("Vui lòng nhập mật khẩu.")

        khoa_den = self._da_khoa_until.get(ten_dang_nhap)
        if khoa_den and datetime.now() < khoa_den:
            con_lai = int((khoa_den - datetime.now()).total_seconds())
            raise LoiNghiepVu(
                f"Tài khoản đang tạm khóa do đăng nhập sai nhiều lần. "
                f"Vui lòng thử lại sau {con_lai} giây."
            )

        nguoi_dung = self.tim(ten_dang_nhap)
        if nguoi_dung is None or not nguoi_dung.xac_minh_mat_khau(mat_khau):
            self._dang_ky_that_bai_lan_thu(ten_dang_nhap)
            cac_lan_thu = self._that_bai_cac_lan_thu.get(ten_dang_nhap, 0)
            con_lai = max(0, cau_hinh.SO_LAN_DANG_NHAP_TOI_DA - cac_lan_thu)
            if con_lai <= 0:
                raise LoiNghiepVu(
                    f"Đăng nhập sai quá {cau_hinh.SO_LAN_DANG_NHAP_TOI_DA} lần. "
                    "Tài khoản tạm khóa trong ít phút."
                )
            raise TuChoiQuyen(
                f"Tên đăng nhập hoặc mật khẩu không đúng. Còn {con_lai} lần thử."
            )

        if not nguoi_dung.hoat_dong:
            raise LoiNghiepVu(
                "Tài khoản đã bị khóa. Vui lòng liên hệ quản trị viên để mở lại."
            )

        self._that_bai_cac_lan_thu.pop(ten_dang_nhap, None)
        self._da_khoa_until.pop(ten_dang_nhap, None)
        self._hien_tai_nguoi_dung = nguoi_dung
        ghi_nhat_ky(ten_dang_nhap, "ĐĂNG NHẬP", f"vai trò {nguoi_dung.vai_tro}")
        return nguoi_dung

    def _dang_ky_that_bai_lan_thu(self, ten_dang_nhap: str) -> None:
        cac_lan_thu = self._that_bai_cac_lan_thu.get(ten_dang_nhap, 0) + 1
        self._that_bai_cac_lan_thu[ten_dang_nhap] = cac_lan_thu
        if cac_lan_thu >= cau_hinh.SO_LAN_DANG_NHAP_TOI_DA:
            self._da_khoa_until[ten_dang_nhap] = datetime.now() + timedelta(
                seconds=cau_hinh.SO_GIAY_KHOA
            )
            ghi_nhat_ky(ten_dang_nhap, "KHÓA TẠM", f"Sai mật khẩu {cac_lan_thu} lần")
        self._nhat_ky.warning("Đăng nhập thất bại cho %s (%d lần)", ten_dang_nhap, cac_lan_thu)

    def dang_xuat(self) -> None:
        if self._hien_tai_nguoi_dung is not None:
            ghi_nhat_ky(self._hien_tai_nguoi_dung.ten_dang_nhap, "ĐĂNG XUẤT")
        self._hien_tai_nguoi_dung = None

    # ------------------------------------------------------------------
    def register(
        self,
        ten_dang_nhap: str,
        ho_ten: str,
        mat_khau: str,
        xac_nhan: str,
    ) -> NguoiDung:
        """Đăng ký tài khoản mới – mặc định vai trò *recruiter*."""
        ten_dang_nhap = kiem_tra_ten_dang_nhap(ten_dang_nhap)
        ho_ten = kiem_tra_ho_ten(ho_ten)
        if mat_khau != xac_nhan:
            raise LoiKiemTra("Mật khẩu nhập lại không khớp. Vui lòng kiểm tra lại.")
        bao_mat.kiem_tra_do_manh_mat_khau(mat_khau)

        if self.tim(ten_dang_nhap) is not None:
            raise LoiTrungLap(
                f"Tên đăng nhập “{ten_dang_nhap}” đã tồn tại. Vui lòng chọn tên khác."
            )

        nguoi_dung = NguoiDungTuyenDung(ten_dang_nhap=ten_dang_nhap, ho_ten=ho_ten)
        nguoi_dung.dat_mat_khau(mat_khau)
        nguoi_dung.kiem_tra_hop_le()
        self._cac_muc.append(nguoi_dung)
        self._luu()
        ghi_nhat_ky(ten_dang_nhap, "ĐĂNG KÝ", f"vai trò {nguoi_dung.vai_tro}")
        return nguoi_dung

    def doi_mat_khau(
        self,
        mat_khau_cu: str,
        mat_khau_moi: str,
        xac_nhan: str,
    ) -> None:
        """Người dùng tự đổi mật khẩu."""
        nguoi_dung = self._hien_tai_nguoi_dung
        if nguoi_dung is None:
            raise TuChoiQuyen("Vui lòng đăng nhập trước khi đổi mật khẩu.")
        if not nguoi_dung.xac_minh_mat_khau(mat_khau_cu):
            raise LoiKiemTra("Mật khẩu hiện tại không đúng.")
        if mat_khau_moi != xac_nhan:
            raise LoiKiemTra("Mật khẩu nhập lại không khớp.")
        if mat_khau_moi == mat_khau_cu:
            raise LoiKiemTra("Mật khẩu mới phải khác mật khẩu hiện tại.")
        bao_mat.kiem_tra_do_manh_mat_khau(mat_khau_moi)

        nguoi_dung.dat_mat_khau(mat_khau_moi)
        self._luu()
        ghi_nhat_ky(nguoi_dung.ten_dang_nhap, "ĐỔI MẬT KHẨU")

    def dat_lai_mat_khau(self, ten_dang_nhap: str, mat_khau_moi: str) -> None:
        """Admin đặt lại mật khẩu cho tài khoản khác."""
        self.yeu_cau(PERMISSION_USER_MANAGE)
        nguoi_dung = self.get(ten_dang_nhap)
        bao_mat.kiem_tra_do_manh_mat_khau(mat_khau_moi)
        nguoi_dung.dat_mat_khau(mat_khau_moi, yeu_cau_doi=True)
        self._luu()
        ghi_nhat_ky(
            self._hien_tai_nguoi_dung.ten_dang_nhap if self._hien_tai_nguoi_dung else "system",
            "ĐẶT LẠI MẬT KHẨU",
            nguoi_dung.ten_dang_nhap,
        )

    # ------------------------------------------------------------------
    def doi_vai_tro(self, ten_dang_nhap: str, vai_tro: str) -> NguoiDung:
        """Đổi vai trò admin ⇄ recruiter."""
        self.yeu_cau(PERMISSION_USER_MANAGE)
        vai_tro = (vai_tro or "").strip().lower()
        if vai_tro not in ROLES:
            raise LoiKiemTra(f"Vai trò phải là: {', '.join(ROLES)}.")

        nguoi_dung = self.get(ten_dang_nhap)
        if nguoi_dung.ten_dang_nhap == getattr(self._hien_tai_nguoi_dung, "ten_dang_nhap", None) and vai_tro != nguoi_dung.vai_tro:
            raise LoiNghiepVu(
                "Không thể tự đổi vai trò của chính mình. "
                "Hãy nhờ một quản trị viên khác thực hiện."
            )
        if nguoi_dung.vai_tro == vai_tro:
            return nguoi_dung
        if nguoi_dung.vai_tro == "admin" and vai_tro != "admin" and self._dem_hoat_dong_admins() <= 1:
            raise LoiNghiepVu("Hệ thống cần ít nhất một quản trị viên đang hoạt động.")
        self._kiem_tra_con_phu_trach(nguoi_dung, "đổi vai trò")

        muc_tieu_class = NguoiDungQuanTri if vai_tro == "admin" else NguoiDungTuyenDung
        da_chuyen_doi = muc_tieu_class(
            ten_dang_nhap=nguoi_dung.ten_dang_nhap,
            ma_mat_khau=nguoi_dung.ma_mat_khau,
            muoi=nguoi_dung.muoi,
            ho_ten=nguoi_dung.ho_ten,
            hoat_dong=nguoi_dung.hoat_dong,
            phai_doi_mat_khau=nguoi_dung.phai_doi_mat_khau,
            tao_luc=nguoi_dung.tao_luc,
        )
        index = self._cac_muc.index(nguoi_dung)
        self._cac_muc[index] = da_chuyen_doi
        self._luu()
        ghi_nhat_ky(
            self._hien_tai_nguoi_dung.ten_dang_nhap if self._hien_tai_nguoi_dung else "system",
            "ĐỔI VAI TRÒ",
            f"{ten_dang_nhap}: {nguoi_dung.vai_tro} → {vai_tro}",
        )
        return da_chuyen_doi

    def dat_hoat_dong(self, ten_dang_nhap: str, hoat_dong: bool) -> NguoiDung:
        """Khóa / mở khóa tài khoản."""
        self.yeu_cau(PERMISSION_USER_MANAGE)
        nguoi_dung = self.get(ten_dang_nhap)
        if nguoi_dung.ten_dang_nhap == getattr(self._hien_tai_nguoi_dung, "ten_dang_nhap", None) and not hoat_dong:
            raise LoiNghiepVu("Không thể tự khóa tài khoản đang đăng nhập.")
        if nguoi_dung.la_quan_tri and not hoat_dong and self._dem_hoat_dong_admins() <= 1:
            raise LoiNghiepVu("Hệ thống cần ít nhất một quản trị viên đang hoạt động.")
        if not hoat_dong:
            self._kiem_tra_con_phu_trach(nguoi_dung, "khóa")
        nguoi_dung.hoat_dong = hoat_dong
        self._luu()
        ghi_nhat_ky(
            self._hien_tai_nguoi_dung.ten_dang_nhap if self._hien_tai_nguoi_dung else "system",
            "MỞ KHÓA" if hoat_dong else "KHÓA TÀI KHOẢN",
            ten_dang_nhap,
        )
        return nguoi_dung

    # ------------------------------------------------------------------
    def cac_nguoi_dung(self) -> list[NguoiDung]:
        return sorted(self._cac_muc, key=lambda muc: (muc.vai_tro, muc.ten_dang_nhap))

    def gan_quan_li_vi_tri(self, quan_li_vi_tri) -> None:
        self._vi_tri_quan_li = quan_li_vi_tri

    def _kiem_tra_con_phu_trach(self, nguoi_dung: NguoiDung, hanh_dong: str) -> None:
        """Nhân viên còn vị trí chưa đóng thì phải giao lại trước, tránh vị trí 'mồ côi'."""
        quan_li = getattr(self, "_vi_tri_quan_li", None)
        if quan_li is None:
            return
        con = [
            vi_tri.id for vi_tri in quan_li._cac_muc
            if vi_tri.nguoi_phu_trach == nguoi_dung.ten_dang_nhap
            and vi_tri.trang_thai != POSITION_STATUS[2]
        ]
        if con:
            raise LoiNghiepVu(
                f"Không thể {hanh_dong} “{nguoi_dung.ten_dang_nhap}”: đang phụ trách "
                f"{len(con)} vị trí chưa đóng ({', '.join(con)}). "
                "Hãy giao các vị trí này cho nhân viên khác ở tab Vị trí trước."
            )

    def dem_quan_tri(self) -> int:
        return len([nguoi_dung for nguoi_dung in self._cac_muc if nguoi_dung.la_quan_tri])

    def _dem_hoat_dong_admins(self) -> int:
        return len([nguoi_dung for nguoi_dung in self._cac_muc if nguoi_dung.la_quan_tri and nguoi_dung.hoat_dong])

    def dam_bao_nguoi_dung_demo(self) -> list[NguoiDung]:
        """Tạo các tài khoản recruiter mẫu trong NHAN_VIEN_MAU (mật khẩu Demo@12345 – chỉ dùng cho demo)."""
        da_tao = []
        for ten_dang_nhap, ho_ten in NHAN_VIEN_MAU:
            if self.tim(ten_dang_nhap) is not None:
                continue
            nguoi_dung = NguoiDungTuyenDung(ten_dang_nhap=ten_dang_nhap, ho_ten=ho_ten)
            nguoi_dung.dat_mat_khau(DEMO_PASSWORD)
            self._cac_muc.append(nguoi_dung)
            da_tao.append(nguoi_dung)
        if da_tao:
            self._luu()
            self._nhat_ky.info("Đã tạo %d tài khoản demo", len(da_tao))
        return da_tao

    def nhan_vai_tro(self, vai_tro: str) -> str:
        return ROLE_LABELS.get(vai_tro, vai_tro)

    # ------------------------------------------------------------------
    def delete(self, ma_thuc_the: str) -> None:
        """Xóa tài khoản (không cho xóa chính mình / admin cuối cùng)."""
        self.yeu_cau(PERMISSION_USER_MANAGE)
        nguoi_dung = self.get(ma_thuc_the)
        if nguoi_dung.ten_dang_nhap == getattr(self._hien_tai_nguoi_dung, "ten_dang_nhap", None):
            raise LoiNghiepVu("Không thể xóa tài khoản đang đăng nhập.")
        if nguoi_dung.la_quan_tri and self._dem_hoat_dong_admins() <= 1:
            raise LoiNghiepVu("Không thể xóa quản trị viên cuối cùng của hệ thống.")
        self._kiem_tra_con_phu_trach(nguoi_dung, "xóa")
        try:
            super().delete(nguoi_dung.ten_dang_nhap)
        except LoiKhongTimThay:  # pragma: no cover - phòng hờ
            pass
