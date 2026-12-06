"""``CandidateManager`` – quản lý ứng viên."""

from __future__ import annotations

import difflib

from hang_so import (
    PERMISSION_CANDIDATE_CREATE,
    PERMISSION_CANDIDATE_DELETE,
    PERMISSION_CANDIDATE_EDIT,
)
from managers.quan_li_co_so import QuanLiCoSo
from models.ung_vien import UngVien
from utils.ngoai_le import LoiNghiepVu
from utils.kiem_tra_du_lieu import chuan_hoa_van_ban


class QuanLiUngVien(QuanLiCoSo):
    MO_HINH = UngVien
    TIEN_TO_MA = "CAN"
    NHAN_THUC_THE = "ứng viên"
    QUYEN_TAO = PERMISSION_CANDIDATE_CREATE
    QUYEN_SUA = PERMISSION_CANDIDATE_EDIT
    QUYEN_XOA = PERMISSION_CANDIDATE_DELETE

    def __init__(self, kho, xac_thuc=None) -> None:
        super().__init__(kho, xac_thuc)
        self._ho_so_quan_li = None

    def gan_quan_li_ho_so(self, quan_li_ho_so) -> None:
        self._ho_so_quan_li = quan_li_ho_so

    # ------------------------------------------------------------------
    def filter(
        self,
        tu_khoa: str = "",
        nguon: str = "",
        vi_tri_id: str = "",
        ky_nang: str = "",
    ) -> list[UngVien]:
        """Tìm gần đúng + lọc kết hợp theo nguồn, vị trí, kỹ năng (F07)."""
        needle = chuan_hoa_van_ban(tu_khoa)
        allowed_ids = None
        if vi_tri_id and self._ho_so_quan_li:
            allowed_ids = {
                ho_so.ung_vien_id
                for ho_so in self._ho_so_quan_li.theo_vi_tri(vi_tri_id)
            }

        cac_ket_qua = []
        for ung_vien in self._cac_muc:
            if allowed_ids is not None and ung_vien.id not in allowed_ids:
                continue
            if nguon and nguon not in ("", "Tất cả") and ung_vien.nguon != nguon:
                continue
            if ky_nang and ky_nang not in ung_vien.cac_ky_nang:
                continue
            if needle:
                haystack = chuan_hoa_van_ban(
                    f"{ung_vien.ho_ten} {ung_vien.email} {ung_vien.dien_thoai} "
                    f"{' '.join(sorted(ung_vien.cac_ky_nang))}"
                )
                if needle not in haystack:
                    continue
            cac_ket_qua.append(ung_vien)
        return sorted(cac_ket_qua, key=lambda muc: muc.id)

    # ------------------------------------------------------------------
    def goi_y_tuong_tu(self, tu_khoa: str, limit: int = 5) -> list[UngVien]:
        """Gợi ý ứng viên gần giống khi tìm chính xác không có kết quả (difflib)."""
        needle = chuan_hoa_van_ban(tu_khoa)
        if not needle:
            return []
        mapping = {chuan_hoa_van_ban(muc.ho_ten): muc for muc in self._cac_muc}
        matches = difflib.get_close_matches(needle, list(mapping.keys()), n=limit, cutoff=0.5)
        return [mapping[name] for name in matches]

    def all_cac_ky_nang(self) -> list[str]:
        cac_ky_nang: set[str] = set()
        for ung_vien in self._cac_muc:
            cac_ky_nang |= ung_vien.cac_ky_nang
        return sorted(cac_ky_nang)

    def tim_theo_email(self, email: str) -> list[UngVien]:
        email = (email or "").strip().lower()
        return [muc for muc in self._cac_muc if muc.email == email]

    def tim_theo_dien_thoai(self, dien_thoai: str) -> UngVien | None:
        dien_thoai = (dien_thoai or "").replace(" ", "").strip()
        for muc in self._cac_muc:
            if muc.dien_thoai == dien_thoai:
                return muc
        return None

    # ------------------------------------------------------------------
    def delete(self, ma_thuc_the: str, cascade: bool = False) -> None:
        """Xóa ứng viên; chặn nếu còn hồ sơ ứng tuyển (trừ khi ``cascade=True``)."""
        self._yeu_cau(self.QUYEN_XOA)
        ung_vien = self.get(ma_thuc_the)
        cac_ho_so = (
            self._ho_so_quan_li.theo_ung_vien(ung_vien.id)
            if self._ho_so_quan_li
            else []
        )
        if cac_ho_so and not cascade:
            raise LoiNghiepVu(
                f"Ứng viên “{ung_vien.ho_ten}” đang có {len(cac_ho_so)} hồ sơ ứng tuyển.\n"
                "Vui lòng xác nhận xóa kèm hồ sơ nếu thực sự muốn xóa."
            )
        if cac_ho_so and cascade and self._ho_so_quan_li:
            self._ho_so_quan_li.xoa_theo_ung_vien(ung_vien.id)
        super().delete(ung_vien.id)
