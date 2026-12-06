"""``PositionManager`` – quản lý vị trí tuyển dụng."""

from __future__ import annotations

from hang_so import (
    PERMISSION_POSITION_CREATE,
    PERMISSION_POSITION_DELETE,
    PERMISSION_POSITION_EDIT,
    POSITION_STATUS_OPEN,
)
from managers.quan_li_co_so import QuanLiCoSo
from models.vi_tri import ViTri
from utils.ngoai_le import LoiNghiepVu
from utils.kiem_tra_du_lieu import chuan_hoa_van_ban


class QuanLiViTri(QuanLiCoSo):
    MO_HINH = ViTri
    TIEN_TO_MA = "POS"
    NHAN_THUC_THE = "vị trí"
    QUYEN_TAO = PERMISSION_POSITION_CREATE
    QUYEN_SUA = PERMISSION_POSITION_EDIT
    QUYEN_XOA = PERMISSION_POSITION_DELETE

    def __init__(self, kho, xac_thuc=None) -> None:
        super().__init__(kho, xac_thuc)
        self._ho_so_quan_li = None

    def gan_quan_li_ho_so(self, quan_li_ho_so) -> None:
        self._ho_so_quan_li = quan_li_ho_so

    # ------------------------------------------------------------------
    def mo_vi_tri(self) -> list[ViTri]:
        return [vi_tri for vi_tri in self._cac_muc if vi_tri.dang_mo()]

    def cac_phong_ban(self) -> list[str]:
        return sorted({vi_tri.phong_ban for vi_tri in self._cac_muc if vi_tri.phong_ban})

    def filter(
        self,
        tu_khoa: str = "",
        phong_ban: str = "",
        trang_thai: str = "",
        chi_xem_dang_mo: bool = False,
    ) -> list[ViTri]:
        """Lọc theo từ khóa + phòng ban + trạng thái (F07)."""
        needle = chuan_hoa_van_ban(tu_khoa)
        cac_ket_qua = []
        for vi_tri in self._cac_muc:
            if needle:
                haystack = chuan_hoa_van_ban(
                    f"{vi_tri.title} {vi_tri.phong_ban} {vi_tri.id} "
                    f"{' '.join(sorted(vi_tri.requirements))}"
                )
                if needle not in haystack:
                    continue
            if phong_ban and phong_ban not in ("", "Tất cả") and vi_tri.phong_ban != phong_ban:
                continue
            if trang_thai and trang_thai not in ("", "Tất cả") and vi_tri.trang_thai != trang_thai:
                continue
            if chi_xem_dang_mo and not vi_tri.dang_mo():
                continue
            cac_ket_qua.append(vi_tri)
        return sorted(cac_ket_qua, key=lambda muc: muc.id)

    def dong_het_han(self) -> int:
        """Tự động chuyển các vị trí quá hạn sang *Đã đóng* (dùng khi khởi động)."""
        changed = 0
        for vi_tri in self._cac_muc:
            if vi_tri.trang_thai == POSITION_STATUS_OPEN and not vi_tri.dang_mo():
                vi_tri.trang_thai = "Đã đóng"
                changed += 1
        if changed:
            self._luu()
        return changed

    # ------------------------------------------------------------------
    def dem_ho_so(self, vi_tri_id: str, chi_hoat_dong: bool = False) -> int:
        if self._ho_so_quan_li is None:
            return 0
        cac_ho_so = self._ho_so_quan_li.theo_vi_tri(vi_tri_id)
        if chi_hoat_dong:
            cac_ho_so = [muc for muc in cac_ho_so if not muc.da_ket_thuc]
        return len(cac_ho_so)

    def delete(self, ma_thuc_the: str, cascade: bool = False) -> None:
        """Xóa vị trí; chặn nếu còn hồ sơ đang xử lý (trừ khi ``cascade=True``)."""
        self._yeu_cau(self.QUYEN_XOA)
        vi_tri = self.get(ma_thuc_the)
        cac_ho_so = (
            self._ho_so_quan_li.theo_vi_tri(vi_tri.id)
            if self._ho_so_quan_li
            else []
        )
        hoat_dong = [muc for muc in cac_ho_so if not muc.da_ket_thuc]
        if hoat_dong and not cascade:
            raise LoiNghiepVu(
                f"Vị trí “{vi_tri.title}” đang có {len(hoat_dong)} hồ sơ chưa kết thúc "
                f"(tổng {len(cac_ho_so)} hồ sơ).\n"
                "Hãy chuyển vị trí sang trạng thái “Đã đóng”, hoặc xác nhận xóa kèm toàn bộ hồ sơ."
            )
        if cac_ho_so and cascade and self._ho_so_quan_li:
            self._ho_so_quan_li.xoa_theo_vi_tri(vi_tri.id)
        super().delete(vi_tri.id)

    def kiem_tra_tieu_de_duy_nhat(self, title: str, bo_qua_id: str = "") -> None:
        """Cảnh báo trùng tên vị trí đang tuyển (không chặn tuyệt đối)."""
        normalized = chuan_hoa_van_ban(title)
        for vi_tri in self._cac_muc:
            if vi_tri.id == bo_qua_id:
                continue
            if chuan_hoa_van_ban(vi_tri.title) == normalized and vi_tri.dang_mo():
                raise LoiNghiepVu(
                    f"Đã có vị trí đang tuyển cùng tên “{vi_tri.title}” ({vi_tri.id}). "
                    "Vui lòng kiểm tra lại để tránh trùng lặp."
                )
