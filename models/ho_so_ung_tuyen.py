"""Lớp ``Application`` (hồ sơ ứng tuyển) và ``StageRecord`` (lịch sử từng vòng)."""

from __future__ import annotations

from datetime import date

from hang_so import (
    APPLICATION_STATUS,
    RESULT_FAIL,
    RESULT_PASS,
    RESULT_PENDING,
    RESULTS,
    STAGES,
    TERMINAL_STATUS,
)
from models.thuc_the_co_so import ThucTheCoSo
from utils.ngoai_le import LoiNghiepVu, LoiKiemTra
from utils.kiem_tra_du_lieu import doc_ngay_hoac_none


class BanGhiGiaiDoan:
    """Một dòng lịch sử của pipeline (giai đoạn, kết quả, ngày, ghi chú)."""

    def __init__(
        self,
        giai_doan: str,
        result: str = RESULT_PENDING,
        when: date | None = None,
        ghi_chu: str = "",
    ) -> None:
        self.giai_doan = giai_doan if giai_doan in STAGES else STAGES[0]
        self.result = result if result in RESULTS else RESULT_PENDING
        self.date: date | None = doc_ngay_hoac_none(when)
        self.ghi_chu = str(ghi_chu or "").strip()

    def sang_dict(self) -> dict:
        return {
            "stage": self.giai_doan,
            "result": self.result,
            "date": self.date.isoformat() if self.date else None,
            "note": self.ghi_chu,
        }

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "BanGhiGiaiDoan":
        du_lieu = du_lieu or {}
        return cls(
            giai_doan=str(du_lieu.get("stage") or STAGES[0]),
            result=str(du_lieu.get("result") or RESULT_PENDING),
            when=du_lieu.get("date"),
            ghi_chu=str(du_lieu.get("note") or ""),
        )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<StageRecord {self.giai_doan} {self.result}>"


class HoSoUngTuyen(ThucTheCoSo):
    """Một lần ứng tuyển của ứng viên vào một vị trí – có pipeline riêng."""

    TIEN_TO_MA = "APP"

    def __init__(
        self,
        ung_vien_id: str = "",
        vi_tri_id: str = "",
        giai_doan: str = STAGES[0],
        trang_thai: str = APPLICATION_STATUS[0],
        lich_su: list[BanGhiGiaiDoan] | None = None,
        ngay_ung_tuyen: date | None = None,
        ma_thuc_the: str = "",
        tao_luc: str = "",
    ) -> None:
        super().__init__(ma_thuc_the, tao_luc)
        self._ung_vien_id = (ung_vien_id or "").strip().upper()
        self._vi_tri_id = (vi_tri_id or "").strip().upper()
        self._giai_doan = giai_doan if giai_doan in STAGES else STAGES[0]
        self._trang_thai = trang_thai if trang_thai in APPLICATION_STATUS else APPLICATION_STATUS[0]
        self._da_ung_tuyen_ngay = doc_ngay_hoac_none(ngay_ung_tuyen) or date.today()
        self._lich_su: list[BanGhiGiaiDoan] = list(lich_su or [])

    # ------------------------------------------------------------------
    @property
    def ung_vien_id(self) -> str:
        return self._ung_vien_id

    @ung_vien_id.setter
    def ung_vien_id(self, gia_tri: str) -> None:
        self._ung_vien_id = (gia_tri or "").strip().upper()

    @property
    def vi_tri_id(self) -> str:
        return self._vi_tri_id

    @vi_tri_id.setter
    def vi_tri_id(self, gia_tri: str) -> None:
        self._vi_tri_id = (gia_tri or "").strip().upper()

    @property
    def giai_doan(self) -> str:
        return self._giai_doan

    @giai_doan.setter
    def giai_doan(self, gia_tri: str) -> None:
        gia_tri = (gia_tri or "").strip()
        self._giai_doan = gia_tri if gia_tri in STAGES else STAGES[0]

    @property
    def trang_thai(self) -> str:
        return self._trang_thai

    @trang_thai.setter
    def trang_thai(self, gia_tri: str) -> None:
        gia_tri = (gia_tri or "").strip()
        self._trang_thai = gia_tri if gia_tri in APPLICATION_STATUS else APPLICATION_STATUS[0]

    @property
    def ngay_ung_tuyen(self) -> date:
        return self._da_ung_tuyen_ngay

    @ngay_ung_tuyen.setter
    def ngay_ung_tuyen(self, gia_tri) -> None:
        self._da_ung_tuyen_ngay = doc_ngay_hoac_none(gia_tri) or date.today()

    @property
    def lich_su(self) -> list[BanGhiGiaiDoan]:
        return list(self._lich_su)

    @property
    def ten_hien_thi(self) -> str:
        return f"{self._ung_vien_id} → {self._vi_tri_id}"

    # ------------------------------------------------------------------
    @property
    def chi_so_giai_doan(self) -> int:
        return STAGES.index(self._giai_doan)

    @property
    def da_ket_thuc(self) -> bool:
        return self._trang_thai in TERMINAL_STATUS

    @property
    def ban_ghi_hien_tai(self) -> BanGhiGiaiDoan | None:
        """Ghi nhận của giai đoạn hiện tại (dòng cuối cùng khớp stage)."""
        for ban_ghi in reversed(self._lich_su):
            if ban_ghi.giai_doan == self._giai_doan:
                return ban_ghi
        return None

    @property
    def ket_qua_hien_tai(self) -> str:
        ban_ghi = self.ban_ghi_hien_tai
        return ban_ghi.result if ban_ghi else RESULT_PENDING

    def co_the_tien(self) -> bool:
        """Chỉ được chuyển vòng khi chưa kết thúc, chưa phải vòng cuối và vòng hiện tại Đạt."""
        if self.da_ket_thuc or self._giai_doan == STAGES[-1]:
            return False
        return self.ket_qua_hien_tai == RESULT_PASS

    def tien(self) -> str:
        """Chuyển sang giai đoạn kế tiếp; trả về tên giai đoạn mới."""
        if self._trang_thai in TERMINAL_STATUS:
            raise LoiNghiepVu(
                f"Hồ sơ đã kết thúc ({self._trang_thai}) nên không thể chuyển vòng. "
                "Quản trị viên có thể mở lại hồ sơ nếu cần."
            )
        if self._giai_doan == STAGES[-1]:
            raise LoiNghiepVu("Hồ sơ đã ở giai đoạn cuối (Đã tuyển).")
        if self.ket_qua_hien_tai != RESULT_PASS:
            raise LoiNghiepVu(
                f"Vòng hiện tại ({self._giai_doan}) chưa có kết quả “Đạt”. "
                "Vui lòng nhập đánh giá Đạt trước khi chuyển vòng."
            )

        new_giai_doan = STAGES[self.chi_so_giai_doan + 1]
        self._giai_doan = new_giai_doan
        self._lich_su.append(BanGhiGiaiDoan(giai_doan=new_giai_doan, result=RESULT_PENDING))
        if new_giai_doan == STAGES[-1]:
            self._trang_thai = "Đã tuyển"
        return new_giai_doan

    def ghi_ket_qua(self, result: str, ghi_chu: str = "", when: date | None = None) -> None:
        """Ghi kết quả cho giai đoạn hiện tại; nếu Không đạt thì loại hồ sơ."""
        if result not in RESULTS:
            raise LoiKiemTra(f"Kết quả phải là: {', '.join(RESULTS)}.")
        if self._trang_thai == "Đã tuyển":
            raise LoiNghiepVu("Ứng viên đã được tuyển, không thể đổi kết quả.")
        if self._trang_thai == "Bị loại":
            raise LoiNghiepVu("Hồ sơ đã bị loại. Quản trị viên cần mở lại trước.")

        ban_ghi = self.ban_ghi_hien_tai
        if ban_ghi is None:
            ban_ghi = BanGhiGiaiDoan(giai_doan=self._giai_doan)
            self._lich_su.append(ban_ghi)
        ban_ghi.result = result
        ban_ghi.ghi_chu = str(ghi_chu or "").strip()
        ban_ghi.date = when or date.today()

        if result == RESULT_FAIL:
            self._trang_thai = "Bị loại"

    def tu_choi(self, ly_do: str = "") -> None:
        """Loại ứng viên ở vòng hiện tại."""
        if self._trang_thai == "Bị loại":
            raise LoiNghiepVu("Hồ sơ này đã bị loại trước đó.")
        if self._trang_thai == "Đã tuyển":
            raise LoiNghiepVu("Ứng viên đã được tuyển, không thể loại.")
        ly_do = str(ly_do or "").strip() or "Không đạt yêu cầu"
        self.ghi_ket_qua(RESULT_FAIL, ly_do)
        self._trang_thai = "Bị loại"

    def withdraw(self, ly_do: str = "") -> None:
        """Ứng viên rút hồ sơ."""
        if self.da_ket_thuc:
            raise LoiNghiepVu(f"Hồ sơ đã kết thúc ({self._trang_thai}).")
        self._trang_thai = "Rút hồ sơ"
        ban_ghi = self.ban_ghi_hien_tai
        if ban_ghi is not None:
            ban_ghi.ghi_chu = str(ly_do or "Ứng viên rút hồ sơ").strip()

    def reopen(self) -> None:
        """Mở lại hồ sơ đã kết thúc (chỉ admin – kiểm tra quyền ở Manager)."""
        if self._trang_thai not in TERMINAL_STATUS:
            raise LoiNghiepVu("Hồ sơ đang xử lý, không cần mở lại.")
        if self._giai_doan == STAGES[-1] and self._lich_su and self._lich_su[-1].giai_doan == STAGES[-1]:
            self._lich_su.pop()
            self._giai_doan = STAGES[-2]
        self._trang_thai = "Đang xử lý"
        ban_ghi = self.ban_ghi_hien_tai
        if ban_ghi is not None and ban_ghi.result == RESULT_FAIL:
            ban_ghi.result = RESULT_PENDING
            ban_ghi.ghi_chu = ""

    # ------------------------------------------------------------------
    def kiem_tra_hop_le(self) -> None:
        cac_loi: list[str] = []
        if not self._ung_vien_id:
            cac_loi.append("Hồ sơ phải gắn với một ứng viên.")
        if not self._vi_tri_id:
            cac_loi.append("Hồ sơ phải gắn với một vị trí tuyển dụng.")
        if self._giai_doan not in STAGES:
            cac_loi.append("Giai đoạn không hợp lệ.")
        if self._trang_thai not in APPLICATION_STATUS:
            cac_loi.append("Trạng thái hồ sơ không hợp lệ.")
        if cac_loi:
            raise LoiKiemTra("\n".join(cac_loi))

    def sang_dict(self) -> dict:
        return {
            "id": self._id,
            "candidate_id": self._ung_vien_id,
            "position_id": self._vi_tri_id,
            "stage": self._giai_doan,
            "status": self._trang_thai,
            "applied_date": self._da_ung_tuyen_ngay.isoformat() if self._da_ung_tuyen_ngay else None,
            "history": [ban_ghi.sang_dict() for ban_ghi in self._lich_su],
            "created_at": self._da_tao_at,
        }

    @classmethod
    def tu_dict(cls, du_lieu: dict) -> "HoSoUngTuyen":
        du_lieu = du_lieu or {}
        lich_su = [
            BanGhiGiaiDoan.tu_dict(muc)
            for muc in (du_lieu.get("history") or [])
            if isinstance(muc, dict)
        ]
        return cls(
            ung_vien_id=cls._str(du_lieu, "candidate_id"),
            vi_tri_id=cls._str(du_lieu, "position_id"),
            giai_doan=cls._str(du_lieu, "stage", STAGES[0]),
            trang_thai=cls._str(du_lieu, "status", APPLICATION_STATUS[0]),
            lich_su=lich_su,
            ngay_ung_tuyen=doc_ngay_hoac_none(du_lieu.get("applied_date")),
            ma_thuc_the=cls._str(du_lieu, "id"),
            tao_luc=cls._str(du_lieu, "created_at"),
        )
