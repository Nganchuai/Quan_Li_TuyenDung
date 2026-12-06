"""Lớp trừu tượng ``BaseEntity`` – gốc của mọi lớp dữ liệu."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from hang_so import DATETIME_FORMAT_ISO


class ThucTheCoSo(ABC):
    """Thực thể có mã định danh và thời điểm tạo.

    - ``to_dict()`` / ``from_dict()``: chuyển đổi sang/ra JSON (abstract).
    - ``validate()``: kiểm tra ràng buộc dữ liệu (abstract) – lớp con bắt buộc ghi đè.
    """

    TIEN_TO_MA = "ENT"

    def __init__(self, ma_thuc_the: str = "", tao_luc: str = "") -> None:
        self._id = (ma_thuc_the or "").strip().upper()
        self._da_tao_at = tao_luc or datetime.now().strftime(DATETIME_FORMAT_ISO)

    # ------------------------------------------------------------------
    # Thuộc tính chung
    # ------------------------------------------------------------------
    @property
    def id(self) -> str:
        return self._id

    @id.setter
    def id(self, gia_tri: str) -> None:
        self._id = (gia_tri or "").strip().upper()

    @property
    def tao_luc(self) -> str:
        return self._da_tao_at

    @property
    def ten_hien_thi(self) -> str:
        """Tên hiển thị ngắn gọn của thực thể (lớp con ghi đè khi cần)."""
        return self._id

    # ------------------------------------------------------------------
    # Hàm hỗ trợ đọc JSON an toàn
    # ------------------------------------------------------------------
    @staticmethod
    def _str(du_lieu: dict, khoa: str, mac_dinh: str = "") -> str:
        gia_tri = du_lieu.get(khoa, mac_dinh)
        return mac_dinh if gia_tri is None else str(gia_tri).strip()

    @staticmethod
    def _int(gia_tri, mac_dinh: int = 0) -> int:
        try:
            return int(float(gia_tri))
        except (TypeError, ValueError):
            return mac_dinh

    @staticmethod
    def _float(gia_tri, mac_dinh: float = 0.0) -> float:
        try:
            return float(gia_tri)
        except (TypeError, ValueError):
            return mac_dinh

    @staticmethod
    def _bool(gia_tri, mac_dinh: bool = True) -> bool:
        if isinstance(gia_tri, bool):
            return gia_tri
        if isinstance(gia_tri, str):
            return gia_tri.strip().lower() in ("1", "true", "yes", "có")
        if gia_tri is None:
            return mac_dinh
        return bool(gia_tri)

    # ------------------------------------------------------------------
    # Giao diện trừu tượng
    # ------------------------------------------------------------------
    @abstractmethod
    def sang_dict(self) -> dict:
        """Chuyển thực thể thành ``dict`` để ghi JSON."""

    @classmethod
    @abstractmethod
    def tu_dict(cls, du_lieu: dict) -> "ThucTheCoSo":
        """Tạo thực thể từ ``dict`` đọc trong JSON."""

    @abstractmethod
    def kiem_tra_hop_le(self) -> None:
        """Kiểm tra dữ liệu; ném ``ValidationError`` nếu không hợp lệ."""

    # ------------------------------------------------------------------
    def __eq__(self, khac) -> bool:
        return isinstance(khac, ThucTheCoSo) and self._id == khac._id

    def __hash__(self) -> int:
        return hash((type(self).__name__, self._id))

    def __repr__(self) -> str:  # pragma: no cover - chỉ phục vụ gỡ lỗi
        return f"<{type(self).__name__} {self._id} {self.ten_hien_thi!r}>"
