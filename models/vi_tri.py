"""Lớp ``Position`` – vị trí tuyển dụng."""

from __future__ import annotations

from datetime import date

from hang_so import POSITION_STATUS, POSITION_STATUS_OPEN
from models.thuc_the_co_so import ThucTheCoSo
from utils.ngoai_le import LoiKiemTra
from utils.kiem_tra_du_lieu import dinh_dang_tien, doc_ngay_hoac_none


class ViTri(ThucTheCoSo):
    """Một vị trí tuyển dụng với yêu cầu kỹ năng lưu bằng ``set``."""

    TIEN_TO_MA = "POS"

    def __init__(
        self,
        title: str = "",
        phong_ban: str = "",
        so_luong: int = 1,
        requirements: set[str] | list[str] | None = None,
        luong_toi_thieu: int = 0,
        luong_toi_da: int = 0,
        ngay_mo: date | None = None,
        han_chot: date | None = None,
        trang_thai: str = POSITION_STATUS_OPEN,
        mo_ta: str = "",
        so_nam_kinh_nghiem_toi_thieu: int = 0,
        nguoi_phu_trach: str = "",
        ma_thuc_the: str = "",
        tao_luc: str = "",
    ) -> None:
        super().__init__(ma_thuc_the, tao_luc)
        # Tên đăng nhập của nhân viên tuyển dụng được giao xử lý vị trí ("" = chưa giao).
        self.nguoi_phu_trach = (nguoi_phu_trach or "").strip().lower()
        self._tieu_de = ""
        self._phong_ban = ""
        self._so_luong = 1
        self._requirements: set[str] = set()
        self._luong_toi_thieu = 0
        self._luong_toi_da = 0
        self._mo_ngay: date | None = None
        self._han_chot: date | None = None
        self._trang_thai = POSITION_STATUS_OPEN
        self._mo_ta = ""
        self._toi_thieu_kinh_nghiem_years = 0

        self.title = title
        self.phong_ban = phong_ban
        self.so_luong = so_luong
        self.requirements = requirements or set()
        self.luong_toi_thieu = luong_toi_thieu
        self.luong_toi_da = luong_toi_da
        self.ngay_mo = ngay_mo
        self.han_chot = han_chot
        self.trang_thai = trang_thai
        self.mo_ta = mo_ta
        self.so_nam_kinh_nghiem_toi_thieu = so_nam_kinh_nghiem_toi_thieu

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------
    @property
    def title(self) -> str:
        return self._tieu_de

    @title.setter
    def title(self, gia_tri: str) -> None:
        self._tieu_de = (gia_tri or "").strip()

    @property
    def phong_ban(self) -> str:
        return self._phong_ban

    @phong_ban.setter
    def phong_ban(self, gia_tri: str) -> None:
        self._phong_ban = (gia_tri or "").strip()

    @property
    def so_luong(self) -> int:
        return self._so_luong

    @so_luong.setter
    def so_luong(self, gia_tri) -> None:
        self._so_luong = self._int(gia_tri, 1)

    @property
    def requirements(self) -> set[str]:
        """Trả về bản sao để bên ngoài không vô tình sửa dữ liệu gốc."""
        return set(self._requirements)

    @requirements.setter
    def requirements(self, gia_tri) -> None:
        if isinstance(gia_tri, str):
            gia_tri = gia_tri.split(",")
        self._requirements = {
            str(muc).strip() for muc in (gia_tri or []) if str(muc).strip()
        }

    def them_yeu_cau(self, ky_nang: str) -> None:
        ky_nang = (ky_nang or "").strip()
        if ky_nang:
            self._requirements.add(ky_nang)

    def xoa_yeu_cau(self, ky_nang: str) -> None:
        self._requirements.discard((ky_nang or "").strip())

    @property
    def luong_toi_thieu(self) -> int:
        return self._luong_toi_thieu

    @luong_toi_thieu.setter
    def luong_toi_thieu(self, gia_tri) -> None:
        self._luong_toi_thieu = max(0, self._int(gia_tri, 0))

    @property
    def luong_toi_da(self) -> int:
        return self._luong_toi_da

    @luong_toi_da.setter
    def luong_toi_da(self, gia_tri) -> None:
        self._luong_toi_da = max(0, self._int(gia_tri, 0))

    @property
    def ngay_mo(self) -> date | None:
        return self._mo_ngay

    @ngay_mo.setter
    def ngay_mo(self, gia_tri) -> None:
        self._mo_ngay = doc_ngay_hoac_none(gia_tri)

    @property
    def han_chot(self) -> date | None:
        return self._han_chot

    @han_chot.setter
    def han_chot(self, gia_tri) -> None:
        self._han_chot = doc_ngay_hoac_none(gia_tri)

    @property
    def trang_thai(self) -> str:
        return self._trang_thai

    @trang_thai.setter
    def trang_thai(self, gia_tri: str) -> None:
        gia_tri = (gia_tri or "").strip()
        self._trang_thai = gia_tri if gia_tri in POSITION_STATUS else POSITION_STATUS_OPEN

    @property
    def mo_ta(self) -> str:
        return self._mo_ta

    @mo_ta.setter
    def mo_ta(self, gia_tri: str) -> None:
        self._mo_ta = str(gia_tri or "").strip()

    @property
    def so_nam_kinh_nghiem_toi_thieu(self) -> int:
        return self._toi_thieu_kinh_nghiem_years

    @so_nam_kinh_nghiem_toi_thieu.setter
    def so_nam_kinh_nghiem_toi_thieu(self, gia_tri) -> None:
        self._toi_thieu_kinh_nghiem_years = max(0, self._int(gia_tri, 0))

    # ------------------------------------------------------------------
    @property
    def ten_hien_thi(self) -> str:
        return self._tieu_de or self._id

    @property
    def luong_khoang_van_ban(self) -> str:
        if not self._luong_toi_thieu and not self._luong_toi_da:
            return "Thỏa thuận"
        return f"{dinh_dang_tien(self._luong_toi_thieu)} – {dinh_dang_tien(self._luong_toi_da)}"

    def dang_mo(self, on_ngay: date | None = None) -> bool:
        """Vị trí còn nhận hồ sơ: đang tuyển và chưa quá hạn nộp."""
        if self._trang_thai != POSITION_STATUS_OPEN:
            return False
        reference = on_ngay or date.today()
        return self._han_chot is None or self._han_chot >= reference

    def con_lai_cac_ngay(self, on_ngay: date | None = None) -> int | None:
        if not self._han_chot:
            return None
        return (self._han_chot - (on_ngay or date.today())).days

    # ------------------------------------------------------------------
    def kiem_tra_hop_le(self) -> None:
        cac_loi: list[str] = []
        if not self._tieu_de:
            cac_loi.append("Tên vị trí không được để trống.")
        if self._so_luong < 1:
            cac_loi.append("Số lượng tuyển phải lớn hơn hoặc bằng 1.")
        if self._luong_toi_thieu < 0 or self._luong_toi_da < 0:
            cac_loi.append("Mức lương không được âm.")
        if self._luong_toi_da and self._luong_toi_da < self._luong_toi_thieu:
            cac_loi.append("Lương tối đa phải lớn hơn hoặc bằng lương tối thiểu.")
        if self._mo_ngay and self._han_chot and self._han_chot < self._mo_ngay:
            cac_loi.append("Hạn nộp hồ sơ phải sau hoặc bằng ngày mở tuyển.")
        if self._trang_thai not in POSITION_STATUS:
            cac_loi.append(f"Trạng thái phải là một trong: {', '.join(POSITION_STATUS)}.")
        if cac_loi:
            raise LoiKiemTra("\n".join(cac_loi))

    def sang_dict(self) -> dict:
        return {
            "id": self._id,
            "title": self._tieu_de,
            "department": self._phong_ban,
            "quantity": self._so_luong,
            "requirements": sorted(self._requirements),
            "min_experience_years": self._toi_thieu_kinh_nghiem_years,
            "salary_min": self._luong_toi_thieu,
            "salary_max": self._luong_toi_da,
            "open_date": self._mo_ngay.isoformat() if self._mo_ngay else None,
            "deadline": self._han_chot.isoformat() if self._han_chot else None,
            "status": self._trang_thai,
            "description": self._mo_ta,
            "recruiter": self.nguoi_phu_trach,
            "created_at": self._da_tao_at,
        }

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "ViTri":
        du_lieu = du_lieu or {}
        requirements = du_lieu.get("requirements") or []
        if isinstance(requirements, str):
            requirements = [muc for muc in requirements.split(",") if muc.strip()]
        return cls(
            title=cls._str(du_lieu, "title"),
            phong_ban=cls._str(du_lieu, "department"),
            so_luong=cls._int(du_lieu.get("quantity"), 1),
            requirements=[str(muc) for muc in requirements],
            luong_toi_thieu=cls._int(du_lieu.get("salary_min"), 0),
            luong_toi_da=cls._int(du_lieu.get("salary_max"), 0),
            ngay_mo=doc_ngay_hoac_none(du_lieu.get("open_date")),
            han_chot=doc_ngay_hoac_none(du_lieu.get("deadline")),
            trang_thai=cls._str(du_lieu, "status", POSITION_STATUS_OPEN),
            mo_ta=str(du_lieu.get("description") or ""),
            so_nam_kinh_nghiem_toi_thieu=cls._int(du_lieu.get("min_experience_years"), 0),
            nguoi_phu_trach=str(du_lieu.get("recruiter") or ""),
            ma_thuc_the=cls._str(du_lieu, "id"),
            tao_luc=cls._str(du_lieu, "created_at"),
        )
