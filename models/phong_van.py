"""Lớp trừu tượng ``Interview`` và hai lớp con ``OnlineInterview`` / ``OfflineInterview``.

Minh họa kế thừa, lớp trừu tượng và đa hình: cùng gọi ``location_info()``
nhưng mỗi loại buổi phỏng vấn trả về thông tin địa điểm khác nhau.
"""

from __future__ import annotations

from abc import ABC
from datetime import datetime, timedelta

import cau_hinh
from hang_so import (
    INTERVIEW_STATUS,
    INTERVIEW_STATUS_CANCELLED,
    INTERVIEW_STATUS_SCHEDULED,
    INTERVIEW_TYPE_LABELS,
    INTERVIEW_TYPE_OFFLINE,
    INTERVIEW_TYPE_ONLINE,
    INTERVIEW_TYPES,
    STAGES,
)
from models.thuc_the_co_so import ThucTheCoSo
from models.danh_gia import DanhGia
from utils.ngoai_le import LoiKiemTra
from utils.kiem_tra_du_lieu import thoi_gian_sang_chuoi, doc_thoi_gian_hoac_none, cat_ngan


class PhongVan(ThucTheCoSo, ABC):
    """Buổi phỏng vấn gắn với một ``Application``."""

    TIEN_TO_MA = "INT"
    LOAI = INTERVIEW_TYPE_OFFLINE

    def __init__(
        self,
        ho_so_id: str = "",
        ten_vong: str = "",
        when: datetime | None = None,
        nguoi_phong_van: str = "",
        trang_thai: str = INTERVIEW_STATUS_SCHEDULED,
        danh_gia: DanhGia | None = None,
        ghi_chu: str = "",
        ma_thuc_the: str = "",
        tao_luc: str = "",
    ) -> None:
        super().__init__(ma_thuc_the, tao_luc)
        self._ho_so_id = (ho_so_id or "").strip().upper()
        self._vong = ten_vong or STAGES[2]
        self._when: datetime | None = doc_thoi_gian_hoac_none(when)
        self._nguoi_phong_van = (nguoi_phong_van or "").strip()
        self._trang_thai = trang_thai if trang_thai in INTERVIEW_STATUS else INTERVIEW_STATUS_SCHEDULED
        self._ket_qua_danh_gia = danh_gia
        self._ghi_chu = str(ghi_chu or "").strip()

    # ------------------------------------------------------------------
    @property
    def ho_so_id(self) -> str:
        return self._ho_so_id

    @ho_so_id.setter
    def ho_so_id(self, gia_tri: str) -> None:
        self._ho_so_id = (gia_tri or "").strip().upper()

    @property
    def ten_vong(self) -> str:
        return self._vong

    @ten_vong.setter
    def ten_vong(self, gia_tri: str) -> None:
        gia_tri = (gia_tri or "").strip()
        self._vong = gia_tri if gia_tri in STAGES else STAGES[2]

    @property
    def when(self) -> datetime | None:
        return self._when

    @when.setter
    def when(self, gia_tri) -> None:
        self._when = doc_thoi_gian_hoac_none(gia_tri)

    @property
    def nguoi_phong_van(self) -> str:
        return self._nguoi_phong_van

    @nguoi_phong_van.setter
    def nguoi_phong_van(self, gia_tri: str) -> None:
        self._nguoi_phong_van = (gia_tri or "").strip()

    @property
    def trang_thai(self) -> str:
        return self._trang_thai

    @trang_thai.setter
    def trang_thai(self, gia_tri: str) -> None:
        self._trang_thai = gia_tri if gia_tri in INTERVIEW_STATUS else INTERVIEW_STATUS_SCHEDULED

    @property
    def danh_gia(self) -> DanhGia | None:
        return self._ket_qua_danh_gia

    @danh_gia.setter
    def danh_gia(self, gia_tri: DanhGia | None) -> None:
        self._ket_qua_danh_gia = gia_tri

    @property
    def ghi_chu(self) -> str:
        return self._ghi_chu

    @ghi_chu.setter
    def ghi_chu(self, gia_tri: str) -> None:
        self._ghi_chu = str(gia_tri or "").strip()

    # ------------------------------------------------------------------
    @property
    def ten_hien_thi(self) -> str:
        return f"{self._vong} – {thoi_gian_sang_chuoi(self._when)}"

    @property
    def loai_nhan(self) -> str:
        return INTERVIEW_TYPE_LABELS.get(self.LOAI, self.LOAI)

    @property
    def nhan_trang_thai(self) -> str:
        return self._trang_thai

    @property
    def la_da_huy(self) -> bool:
        return self._trang_thai == INTERVIEW_STATUS_CANCELLED

    def dia_diem_thong_tin(self) -> str:
        """Thông tin địa điểm/hình thức – lớp con bắt buộc ghi đè."""
        raise NotImplementedError

    def trung(self, khac: "PhongVan", thoi_luong_phut: int | None = None) -> bool:
        """Kiểm tra trùng khung giờ với cùng người phỏng vấn."""
        if not isinstance(khac, PhongVan):
            return False
        if self._nguoi_phong_van.strip().lower() != khac._nguoi_phong_van.strip().lower():
            return False
        return self.trung_gio(khac, thoi_luong_phut)

    def trung_gio(self, khac: "PhongVan", thoi_luong_phut: int | None = None) -> bool:
        """Hai buổi (chưa hủy) có khung giờ giao nhau, bất kể người phỏng vấn."""
        if not isinstance(khac, PhongVan):
            return False
        if khac is self or khac.id == self.id:
            return False
        if not self._when or not khac._when:
            return False
        if self.la_da_huy or khac.la_da_huy:
            return False
        thoi_luong = timedelta(
            minutes=thoi_luong_phut or cau_hinh.THOI_LUONG_PHONG_VAN_PHUT
        )
        bat_dau_self, ket_thuc_self = self._when, self._when + thoi_luong
        bat_dau_khac, ket_thuc_khac = khac._when, khac._when + thoi_luong
        return bat_dau_self < ket_thuc_khac and bat_dau_khac < ket_thuc_self

    # ------------------------------------------------------------------
    def kiem_tra_hop_le(self) -> None:
        cac_loi: list[str] = []
        if not self._ho_so_id:
            cac_loi.append("Buổi phỏng vấn phải gắn với một hồ sơ ứng tuyển.")
        if not self._when:
            cac_loi.append("Vui lòng chọn ngày giờ phỏng vấn.")
        if not self._nguoi_phong_van:
            cac_loi.append("Vui lòng nhập người phỏng vấn.")
        if self._vong not in STAGES:
            cac_loi.append("Vòng phỏng vấn không hợp lệ.")
        if self._ket_qua_danh_gia is not None:
            try:
                self._ket_qua_danh_gia.kiem_tra_hop_le()
            except LoiKiemTra as exc:
                cac_loi.append(str(exc))
        if cac_loi:
            raise LoiKiemTra("\n".join(cac_loi))

    # ------------------------------------------------------------------
    def _co_so_dict(self) -> dict:
        return {
            "id": self._id,
            "type": self.LOAI,
            "application_id": self._ho_so_id,
            "round": self._vong,
            "datetime": (
                self._when.strftime("%Y-%m-%dT%H:%M:%S") if self._when else None
            ),
            "interviewer": self._nguoi_phong_van,
            "status": self._trang_thai,
            "note": self._ghi_chu,
            "evaluation": self._ket_qua_danh_gia.sang_dict() if self._ket_qua_danh_gia else None,
            "created_at": self._da_tao_at,
        }

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "PhongVan":
        """Đọc JSON và tự chọn lớp con theo trường ``type`` (đa hình)."""
        du_lieu = du_lieu or {}
        kind = str(du_lieu.get("type") or INTERVIEW_TYPE_OFFLINE).strip().lower()
        if kind not in INTERVIEW_TYPES:
            kind = INTERVIEW_TYPE_OFFLINE
        muc_tieu = PhongVanTrucTuyen if kind == INTERVIEW_TYPE_ONLINE else PhongVanNgoaiTuyen
        return muc_tieu._tu_dict_chung(du_lieu)

    @classmethod
    def _tu_dict_chung(cls, du_lieu: dict) -> "PhongVan":
        danh_gia_du_lieu = du_lieu.get("evaluation")
        danh_gia = (
            DanhGia.tu_dict(danh_gia_du_lieu)
            if isinstance(danh_gia_du_lieu, dict)
            else None
        )
        return cls(
            ho_so_id=cls._str(du_lieu, "application_id"),
            ten_vong=cls._str(du_lieu, "round", STAGES[2]),
            when=doc_thoi_gian_hoac_none(du_lieu.get("datetime")),
            nguoi_phong_van=cls._str(du_lieu, "interviewer"),
            trang_thai=cls._str(du_lieu, "status", INTERVIEW_STATUS_SCHEDULED),
            danh_gia=danh_gia,
            ghi_chu=str(du_lieu.get("note") or ""),
            ma_thuc_the=cls._str(du_lieu, "id"),
            tao_luc=cls._str(du_lieu, "created_at"),
        )


class PhongVanTrucTuyen(PhongVan):
    """Phỏng vấn trực tuyến qua link họp."""

    LOAI = INTERVIEW_TYPE_ONLINE

    def __init__(self, link_hop: str = "", **kwargs) -> None:
        super().__init__(**kwargs)
        self._hop_lien_ket = (link_hop or "").strip()

    @property
    def link_hop(self) -> str:
        return self._hop_lien_ket

    @link_hop.setter
    def link_hop(self, gia_tri: str) -> None:
        self._hop_lien_ket = (gia_tri or "").strip()

    def dia_diem_thong_tin(self) -> str:
        return self._hop_lien_ket or "Chưa có link họp"

    @property
    def dia_diem_nhan(self) -> str:
        return cat_ngan(self.dia_diem_thong_tin(), 45)

    def kiem_tra_hop_le(self) -> None:
        super().kiem_tra_hop_le()
        if self._hop_lien_ket and not self._hop_lien_ket.lower().startswith("http"):
            raise LoiKiemTra(
                "Link họp phải bắt đầu bằng http:// hoặc https:// (VD: https://meet.example.com/abc)."
            )

    def sang_dict(self) -> dict:
        du_lieu = self._co_so_dict()
        du_lieu["meeting_link"] = self._hop_lien_ket
        return du_lieu

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "PhongVanTrucTuyen":
        phong_van = cls._tu_dict_chung(du_lieu or {})
        phong_van.link_hop = cls._str(du_lieu or {}, "meeting_link")
        return phong_van


class PhongVanNgoaiTuyen(PhongVan):
    """Phỏng vấn trực tiếp tại phòng/địa chỉ cụ thể."""

    LOAI = INTERVIEW_TYPE_OFFLINE

    def __init__(self, phong: str = "", dia_chi: str = "", **kwargs) -> None:
        super().__init__(**kwargs)
        self._phong = (phong or "").strip()
        self._dia_chi = (dia_chi or "").strip()

    @property
    def phong(self) -> str:
        return self._phong

    @phong.setter
    def phong(self, gia_tri: str) -> None:
        self._phong = (gia_tri or "").strip()

    @property
    def dia_chi(self) -> str:
        return self._dia_chi

    @dia_chi.setter
    def dia_chi(self, gia_tri: str) -> None:
        self._dia_chi = (gia_tri or "").strip()

    def dia_diem_thong_tin(self) -> str:
        parts = [part for part in (self._phong, self._dia_chi) if part]
        return " – ".join(parts) if parts else "Chưa có địa điểm"

    @property
    def dia_diem_nhan(self) -> str:
        return cat_ngan(self.dia_diem_thong_tin(), 45)

    def sang_dict(self) -> dict:
        du_lieu = self._co_so_dict()
        du_lieu["room"] = self._phong
        du_lieu["address"] = self._dia_chi
        return du_lieu

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "PhongVanNgoaiTuyen":
        phong_van = cls._tu_dict_chung(du_lieu or {})
        phong_van.phong = cls._str(du_lieu or {}, "room")
        phong_van.dia_chi = cls._str(du_lieu or {}, "address")
        return phong_van
