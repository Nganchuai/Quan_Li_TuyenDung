"""Lớp ``Candidate`` – ứng viên."""

from __future__ import annotations

from datetime import date

from hang_so import SOURCES
from models.thuc_the_co_so import ThucTheCoSo
from utils.ngoai_le import LoiKiemTra
from utils.kiem_tra_du_lieu import (
    tinh_tuoi,
    la_email_hop_le,
    la_ho_ten_hop_le,
    la_dien_thoai_hop_le,
    doc_ngay_hoac_none,
    kiem_tra_tuoi,
)


class UngVien(ThucTheCoSo):
    """Hồ sơ cá nhân của ứng viên (tách khỏi ``Application`` – xem mục 3.3)."""

    TIEN_TO_MA = "CAN"

    def __init__(
        self,
        ho_ten: str = "",
        email: str = "",
        dien_thoai: str = "",
        ngay_sinh: date | None = None,
        nguon: str = "",
        cac_ky_nang: set[str] | list[str] | None = None,
        duong_dan_cv: str = "",
        ghi_chu: str = "",
        ma_thuc_the: str = "",
        tao_luc: str = "",
    ) -> None:
        super().__init__(ma_thuc_the, tao_luc)
        self._day_du_ten = ""
        self._email = ""
        self._dien_thoai = ""
        self._sinh_ngay: date | None = None
        self._nguon = ""
        self._cac_ky_nang: set[str] = set()
        self._cv_duong_dan = ""
        self._ghi_chu = ""

        self.ho_ten = ho_ten
        self.email = email
        self.dien_thoai = dien_thoai
        self.ngay_sinh = ngay_sinh
        self.nguon = nguon
        self.cac_ky_nang = cac_ky_nang or set()
        self.duong_dan_cv = duong_dan_cv
        self.ghi_chu = ghi_chu

    # ------------------------------------------------------------------
    @property
    def ho_ten(self) -> str:
        return self._day_du_ten

    @ho_ten.setter
    def ho_ten(self, gia_tri: str) -> None:
        self._day_du_ten = " ".join((gia_tri or "").split())

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, gia_tri: str) -> None:
        self._email = (gia_tri or "").strip().lower()

    @property
    def dien_thoai(self) -> str:
        return self._dien_thoai

    @dien_thoai.setter
    def dien_thoai(self, gia_tri: str) -> None:
        self._dien_thoai = (gia_tri or "").replace(" ", "").strip()

    @property
    def ngay_sinh(self) -> date | None:
        return self._sinh_ngay

    @ngay_sinh.setter
    def ngay_sinh(self, gia_tri) -> None:
        self._sinh_ngay = doc_ngay_hoac_none(gia_tri)

    @property
    def nguon(self) -> str:
        return self._nguon

    @nguon.setter
    def nguon(self, gia_tri: str) -> None:
        gia_tri = (gia_tri or "").strip()
        self._nguon = gia_tri or SOURCES[-1]

    @property
    def cac_ky_nang(self) -> set[str]:
        return set(self._cac_ky_nang)

    @cac_ky_nang.setter
    def cac_ky_nang(self, gia_tri) -> None:
        if isinstance(gia_tri, str):
            gia_tri = gia_tri.split(",")
        self._cac_ky_nang = {str(muc).strip() for muc in (gia_tri or []) if str(muc).strip()}

    def them_ky_nang(self, ky_nang: str) -> None:
        ky_nang = (ky_nang or "").strip()
        if ky_nang:
            self._cac_ky_nang.add(ky_nang)

    def xoa_ky_nang(self, ky_nang: str) -> None:
        self._cac_ky_nang.discard((ky_nang or "").strip())

    @property
    def duong_dan_cv(self) -> str:
        return self._cv_duong_dan

    @duong_dan_cv.setter
    def duong_dan_cv(self, gia_tri: str) -> None:
        self._cv_duong_dan = (gia_tri or "").strip()

    @property
    def ghi_chu(self) -> str:
        return self._ghi_chu

    @ghi_chu.setter
    def ghi_chu(self, gia_tri: str) -> None:
        self._ghi_chu = str(gia_tri or "").strip()

    # ------------------------------------------------------------------
    @property
    def ten_hien_thi(self) -> str:
        return self._day_du_ten or self._id

    def tuoi(self, on_ngay: date | None = None) -> int | None:
        return tinh_tuoi(self._sinh_ngay, on_ngay)

    def khop_tu_khoa(self, tu_khoa: str) -> bool:
        """Tìm gần đúng theo tên/email/SĐT (đã bỏ dấu, không phân biệt hoa thường)."""
        from utils.kiem_tra_du_lieu import chuan_hoa_van_ban

        needle = chuan_hoa_van_ban(tu_khoa)
        if not needle:
            return True
        haystack = chuan_hoa_van_ban(f"{self._day_du_ten} {self._email} {self._dien_thoai}")
        return needle in haystack

    # ------------------------------------------------------------------
    def kiem_tra_hop_le(self) -> None:
        cac_loi: list[str] = []
        if not self._day_du_ten:
            cac_loi.append("Họ tên không được để trống.")
        elif not la_ho_ten_hop_le(self._day_du_ten):
            cac_loi.append("Họ tên chỉ được chứa chữ cái, khoảng trắng, dấu gạch ngang.")

        if not self._email:
            cac_loi.append("Email không được để trống.")
        elif not la_email_hop_le(self._email):
            cac_loi.append(
                "Email không hợp lệ. Vui lòng nhập đúng dạng ten@tenmien.com "
                "(VD: an.nguyen@gmail.com)."
            )

        if not self._dien_thoai:
            cac_loi.append("Số điện thoại không được để trống.")
        elif not la_dien_thoai_hop_le(self._dien_thoai):
            cac_loi.append(
                "Số điện thoại không hợp lệ. Vui lòng nhập 10 số bắt đầu bằng "
                "03/05/07/08/09 (VD: 0901234567)."
            )

        try:
            kiem_tra_tuoi(self._sinh_ngay)
        except LoiKiemTra as exc:
            cac_loi.append(str(exc))

        if cac_loi:
            raise LoiKiemTra("\n".join(cac_loi))

    def sang_dict(self) -> dict:
        return {
            "id": self._id,
            "full_name": self._day_du_ten,
            "email": self._email,
            "phone": self._dien_thoai,
            "birth_date": self._sinh_ngay.isoformat() if self._sinh_ngay else None,
            "source": self._nguon,
            "skills": sorted(self._cac_ky_nang),
            "cv_path": self._cv_duong_dan,
            "note": self._ghi_chu,
            "created_at": self._da_tao_at,
        }

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "UngVien":
        du_lieu = du_lieu or {}
        cac_ky_nang = du_lieu.get("skills") or []
        if isinstance(cac_ky_nang, str):
            cac_ky_nang = [muc for muc in cac_ky_nang.split(",") if muc.strip()]
        return cls(
            ho_ten=cls._str(du_lieu, "full_name"),
            email=cls._str(du_lieu, "email"),
            dien_thoai=cls._str(du_lieu, "phone"),
            ngay_sinh=doc_ngay_hoac_none(du_lieu.get("birth_date")),
            nguon=cls._str(du_lieu, "source", SOURCES[-1]),
            cac_ky_nang=[str(muc) for muc in cac_ky_nang],
            duong_dan_cv=cls._str(du_lieu, "cv_path"),
            ghi_chu=str(du_lieu.get("note") or ""),
            ma_thuc_the=cls._str(du_lieu, "id"),
            tao_luc=cls._str(du_lieu, "created_at"),
        )
