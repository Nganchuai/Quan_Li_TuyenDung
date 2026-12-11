"""Lớp ``User`` và hai lớp con ``AdminUser`` / ``RecruiterUser``.

Minh họa kế thừa + ghi đè phương thức ``permissions()`` để phân quyền.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from hang_so import (
    ADMIN_PERMISSIONS,
    RECRUITER_PERMISSIONS,
    ROLE_LABELS,
    ROLES,
)
from models.thuc_the_co_so import ThucTheCoSo
from utils import bao_mat
from utils.ngoai_le import LoiKiemTra
from utils.kiem_tra_du_lieu import la_ho_ten_hop_le, la_ten_dang_nhap_hop_le


class NguoiDung(ThucTheCoSo, ABC):
    """Tài khoản đăng nhập hệ thống."""

    TIEN_TO_MA = "USR"
    VAI_TRO = "recruiter"

    def __init__(
        self,
        ten_dang_nhap: str = "",
        ma_mat_khau: str = "",
        muoi: str = "",
        ho_ten: str = "",
        hoat_dong: bool = True,
        phai_doi_mat_khau: bool = False,
        ma_thuc_the: str = "",
        tao_luc: str = "",
    ) -> None:
        ten_dang_nhap = (ten_dang_nhap or ma_thuc_the or "").strip().lower()
        super().__init__(ma_thuc_the or ten_dang_nhap, tao_luc)
        self._id = ten_dang_nhap
        self._mat_khau_ma_hoa = ma_mat_khau or ""
        self._muoi = muoi or ""
        self._day_du_ten = " ".join((ho_ten or "").split())
        self._hoat_dong = bool(hoat_dong)
        self._phai_doi_mat_khau = bool(phai_doi_mat_khau)
        self._that_bai_cac_lan_thu = 0
        self._da_khoa_until = None

    # ------------------------------------------------------------------
    @property
    def ten_dang_nhap(self) -> str:
        return self._id

    @property
    def ma_mat_khau(self) -> str:
        return self._mat_khau_ma_hoa

    @property
    def muoi(self) -> str:
        return self._muoi

    @property
    def ho_ten(self) -> str:
        return self._day_du_ten

    @ho_ten.setter
    def ho_ten(self, gia_tri: str) -> None:
        self._day_du_ten = " ".join((gia_tri or "").split())

    @property
    def vai_tro(self) -> str:
        return self.VAI_TRO

    @property
    def nhan_vai_tro(self) -> str:
        return ROLE_LABELS.get(self.VAI_TRO, self.VAI_TRO)

    @property
    def hoat_dong(self) -> bool:
        return self._hoat_dong

    @hoat_dong.setter
    def hoat_dong(self, gia_tri) -> None:
        self._hoat_dong = bool(gia_tri)

    @property
    def phai_doi_mat_khau(self) -> bool:
        return self._phai_doi_mat_khau

    @phai_doi_mat_khau.setter
    def phai_doi_mat_khau(self, gia_tri) -> None:
        self._phai_doi_mat_khau = bool(gia_tri)

    @property
    def ten_hien_thi(self) -> str:
        return self._day_du_ten or self._id

    @property
    def la_quan_tri(self) -> bool:
        return self.VAI_TRO == "admin"

    # ------------------------------------------------------------------
    # Mật khẩu
    # ------------------------------------------------------------------
    def dat_mat_khau(self, mat_khau: str, yeu_cau_doi: bool = False) -> None:
        bao_mat.kiem_tra_do_manh_mat_khau(mat_khau)
        self._muoi, self._mat_khau_ma_hoa = bao_mat.ma_hoa_mat_khau(mat_khau)
        self._phai_doi_mat_khau = yeu_cau_doi

    def xac_minh_mat_khau(self, mat_khau: str) -> bool:
        return bao_mat.xac_minh_mat_khau(mat_khau, self._muoi, self._mat_khau_ma_hoa)

    # ------------------------------------------------------------------
    # Phân quyền
    # ------------------------------------------------------------------
    @abstractmethod
    def cac_quyen(self) -> frozenset[str]:
        """Tập quyền của vai trò – mỗi lớp con trả về một tập khác nhau."""

    def co_quyen(self, action: str) -> bool:
        return action in self.cac_quyen()

    # ------------------------------------------------------------------
    def kiem_tra_hop_le(self) -> None:
        cac_loi: list[str] = []
        if not self._id:
            cac_loi.append("Tên đăng nhập không được để trống.")
        elif not la_ten_dang_nhap_hop_le(self._id):
            cac_loi.append("Tên đăng nhập phải dài 4–20 ký tự, chỉ gồm chữ, số và dấu gạch dưới.")
        if self._day_du_ten and not la_ho_ten_hop_le(self._day_du_ten):
            cac_loi.append("Họ tên chỉ được chứa chữ cái và khoảng trắng.")
        if not self._day_du_ten:
            cac_loi.append("Họ tên không được để trống.")
        if not self._muoi or not self._mat_khau_ma_hoa:
            cac_loi.append("Tài khoản chưa có mật khẩu.")
        if self.VAI_TRO not in ROLES:
            cac_loi.append("Vai trò không hợp lệ.")
        if cac_loi:
            raise LoiKiemTra("\n".join(cac_loi))

    def sang_dict(self) -> dict:
        return {
            "username": self._id,
            "full_name": self._day_du_ten,
            "role": self.VAI_TRO,
            "salt": self._muoi,
            "password_hash": self._mat_khau_ma_hoa,
            "active": self._hoat_dong,
            "must_change_password": self._phai_doi_mat_khau,
            "created_at": self._da_tao_at,
        }

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "NguoiDung":
        du_lieu = du_lieu or {}
        vai_tro = cls._str(du_lieu, "role", "recruiter").lower()
        muc_tieu = NguoiDungQuanTri if vai_tro == "admin" else NguoiDungTuyenDung
        ten_dang_nhap = cls._str(du_lieu, "username") or cls._str(du_lieu, "id")
        return muc_tieu(
            ten_dang_nhap=ten_dang_nhap,
            ma_mat_khau=cls._str(du_lieu, "password_hash"),
            muoi=cls._str(du_lieu, "salt"),
            ho_ten=cls._str(du_lieu, "full_name"),
            hoat_dong=cls._bool(du_lieu.get("active"), True),
            phai_doi_mat_khau=cls._bool(du_lieu.get("must_change_password"), False),
            tao_luc=cls._str(du_lieu, "created_at"),
        )


class NguoiDungQuanTri(NguoiDung):
    """Quản trị viên: lập vị trí, giao việc, xem toàn bộ dữ liệu, quản lý tài khoản và dữ liệu."""

    VAI_TRO = "admin"

    def cac_quyen(self) -> frozenset[str]:
        return ADMIN_PERMISSIONS


class NguoiDungTuyenDung(NguoiDung):
    """Nhân viên tuyển dụng: xử lý hồ sơ, phỏng vấn trong phạm vi các vị trí được giao."""

    VAI_TRO = "recruiter"

    def cac_quyen(self) -> frozenset[str]:
        return RECRUITER_PERMISSIONS
