"""Lớp ``Evaluation`` – đánh giá kết quả một buổi phỏng vấn."""

from __future__ import annotations

from hang_so import MAX_SCORE, MIN_SCORE, RESULT_FAIL, RESULT_PASS
from models.thuc_the_co_so import ThucTheCoSo
from utils.ngoai_le import LoiKiemTra


class DanhGia(ThucTheCoSo):
    """Điểm số + nhận xét + kết quả Đạt/Không đạt của một vòng phỏng vấn."""

    TIEN_TO_MA = "EVA"
    CAC_KET_QUA_HOP_LE = (RESULT_PASS, RESULT_FAIL)

    def __init__(
        self,
        phong_van_id: str = "",
        diem: float = 0.0,
        binh_luan: str = "",
        result: str = RESULT_PASS,
        nguoi_danh_gia: str = "",
        ma_thuc_the: str = "",
        tao_luc: str = "",
    ) -> None:
        super().__init__(ma_thuc_the, tao_luc)
        self._phong_van_id = (phong_van_id or "").strip().upper()
        self._diem = self._float(diem, 0.0)
        self._binh_luan = str(binh_luan or "").strip()
        self._ket_qua = result if result in self.CAC_KET_QUA_HOP_LE else RESULT_PASS
        self._nguoi_danh_gia = (nguoi_danh_gia or "").strip()

    @property
    def phong_van_id(self) -> str:
        return self._phong_van_id

    @phong_van_id.setter
    def phong_van_id(self, gia_tri: str) -> None:
        self._phong_van_id = (gia_tri or "").strip().upper()

    @property
    def diem(self) -> float:
        return self._diem

    @diem.setter
    def diem(self, gia_tri) -> None:
        self._diem = self._float(gia_tri, 0.0)

    @property
    def binh_luan(self) -> str:
        return self._binh_luan

    @binh_luan.setter
    def binh_luan(self, gia_tri: str) -> None:
        self._binh_luan = str(gia_tri or "").strip()

    @property
    def result(self) -> str:
        return self._ket_qua

    @result.setter
    def result(self, gia_tri: str) -> None:
        self._ket_qua = gia_tri if gia_tri in self.CAC_KET_QUA_HOP_LE else RESULT_PASS

    @property
    def nguoi_danh_gia(self) -> str:
        return self._nguoi_danh_gia

    @nguoi_danh_gia.setter
    def nguoi_danh_gia(self, gia_tri: str) -> None:
        self._nguoi_danh_gia = (gia_tri or "").strip()

    @property
    def nhan_ket_qua(self) -> str:
        return "Đạt" if self._ket_qua == RESULT_PASS else "Không đạt"

    def kiem_tra_hop_le(self) -> None:
        cac_loi: list[str] = []
        if not (MIN_SCORE <= self._diem <= MAX_SCORE):
            cac_loi.append(
                f"Điểm đánh giá phải trong khoảng {MIN_SCORE:g}–{MAX_SCORE:g} "
                f"(bạn nhập: {self._diem:g})."
            )
        if self._ket_qua not in self.CAC_KET_QUA_HOP_LE:
            cac_loi.append("Kết quả đánh giá chỉ có thể là Đạt hoặc Không đạt.")
        if cac_loi:
            raise LoiKiemTra("\n".join(cac_loi))

    def sang_dict(self) -> dict:
        return {
            "interview_id": self._phong_van_id,
            "score": self._diem,
            "comment": self._binh_luan,
            "result": self._ket_qua,
            "evaluator": self._nguoi_danh_gia,
            "created_at": self._da_tao_at,
        }

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "DanhGia":
        du_lieu = du_lieu or {}
        return cls(
            phong_van_id=cls._str(du_lieu, "interview_id"),
            diem=cls._float(du_lieu.get("score"), 0.0),
            binh_luan=str(du_lieu.get("comment") or ""),
            result=cls._str(du_lieu, "result", RESULT_PASS),
            nguoi_danh_gia=cls._str(du_lieu, "evaluator"),
            tao_luc=cls._str(du_lieu, "created_at"),
        )
