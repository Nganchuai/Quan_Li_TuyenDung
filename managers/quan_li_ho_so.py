"""``ApplicationManager`` – tiếp nhận hồ sơ và điều khiển pipeline."""

from __future__ import annotations

from datetime import date

from hang_so import (
    PERMISSION_APPLICATION_ADVANCE,
    PERMISSION_APPLICATION_CREATE,
    PERMISSION_APPLICATION_DELETE,
    PERMISSION_APPLICATION_REJECT,
    PERMISSION_APPLICATION_REOPEN,
    PERMISSION_EVALUATION_MANAGE,
    RESULT_PASS,
    POSITION_STATUS,
    STAGES,
)
from managers.quan_li_co_so import QuanLiCoSo
from models.ho_so_ung_tuyen import HoSoUngTuyen, BanGhiGiaiDoan
from utils.ngoai_le import LoiNghiepVu, LoiTrungLap, LoiKhongTimThay, LoiKiemTra
from utils.nhat_ky import ghi_nhat_ky


class QuanLiHoSo(QuanLiCoSo):
    """Mỗi ``Application`` có pipeline riêng; mọi thay đổi stage đều qua đây."""

    MO_HINH = HoSoUngTuyen
    TIEN_TO_MA = "APP"
    NHAN_THUC_THE = "hồ sơ"
    QUYEN_TAO = PERMISSION_APPLICATION_CREATE
    QUYEN_SUA = PERMISSION_APPLICATION_ADVANCE
    QUYEN_XOA = None  # chỉ xóa qua cascade từ Position/Candidate (đã kiểm tra quyền)

    def __init__(self, kho, xac_thuc=None, quan_li_ung_vien=None, quan_li_vi_tri=None) -> None:
        super().__init__(kho, xac_thuc)
        self._ung_vien_quan_li = quan_li_ung_vien
        self._vi_tri_quan_li = quan_li_vi_tri
        self._phong_van_quan_li = None

    def gan_quan_li_phong_van(self, quan_li_phong_van) -> None:
        self._phong_van_quan_li = quan_li_phong_van

    def _bo_loc(self):
        if self._ten_pham_vi() is None or self._vi_tri_quan_li is None:
            return None
        cac_vi_tri = {vi_tri.id for vi_tri in self._vi_tri_quan_li.items}
        return lambda ho_so: ho_so.vi_tri_id in cac_vi_tri

    # ------------------------------------------------------------------
    def tao_ho_so(
        self,
        ung_vien_id: str,
        vi_tri_id: str,
        ngay_ung_tuyen: date | str | None = None,
        he_thong: bool = False,
    ) -> HoSoUngTuyen:
        """Tiếp nhận hồ sơ: kiểm tra ứng viên, vị trí, trùng email trong cùng vị trí.

        ``system=True`` dùng cho cổng ứng tuyển công khai (đã kiểm tra dữ liệu
        ở tầng dịch vụ nên bỏ qua kiểm tra quyền).
        """
        if not he_thong:
            self._yeu_cau(PERMISSION_APPLICATION_CREATE)
        if self._ung_vien_quan_li is None or self._vi_tri_quan_li is None:
            raise LoiNghiepVu("Hệ thống chưa nạp đủ dữ liệu để tạo hồ sơ.")

        ung_vien = self._ung_vien_quan_li.get(ung_vien_id)
        vi_tri = self._vi_tri_quan_li.get(vi_tri_id)
        if not he_thong:
            self._vi_tri_quan_li.kiem_tra_pham_vi(vi_tri)

        if not vi_tri.dang_mo():
            raise LoiNghiepVu(
                f"Vị trí “{vi_tri.title}” không còn nhận hồ sơ "
                f"(trạng thái: {vi_tri.trang_thai}). Vui lòng chọn vị trí khác."
            )

        for existing in self._cac_muc:
            if existing.ung_vien_id == ung_vien.id and existing.vi_tri_id == vi_tri.id:
                raise LoiTrungLap(
                    f"Ứng viên “{ung_vien.ho_ten}” đã có hồ sơ ứng tuyển vào vị trí "
                    f"“{vi_tri.title}” (mã {existing.id})."
                )

        for existing in self._cac_muc:
            if existing.vi_tri_id != vi_tri.id:
                continue
            khac = self._ung_vien_quan_li.tim(existing.ung_vien_id)
            if khac and khac.id != ung_vien.id and khac.email == ung_vien.email:
                raise LoiTrungLap(
                    f"Email “{ung_vien.email}” đã được dùng cho hồ sơ {existing.id} "
                    f"của vị trí “{vi_tri.title}”. Mỗi email chỉ ứng tuyển một lần cho một vị trí."
                )

        ho_so = HoSoUngTuyen(
            ung_vien_id=ung_vien.id,
            vi_tri_id=vi_tri.id,
            giai_doan=STAGES[0],
            trang_thai="Đang xử lý",
            ngay_ung_tuyen=ngay_ung_tuyen or date.today(),
        )
        ho_so._lich_su.append(
            BanGhiGiaiDoan(
                giai_doan=STAGES[0],
                result=RESULT_PASS,
                when=ho_so.ngay_ung_tuyen,
                ghi_chu="Tiếp nhận hồ sơ",
            )
        )
        return self.add(ho_so, he_thong=he_thong)

    # ------------------------------------------------------------------
    def tien(self, ho_so_id: str) -> tuple[HoSoUngTuyen, str]:
        """Chuyển hồ sơ sang vòng kế tiếp (yêu cầu vòng hiện tại Đạt)."""
        self._yeu_cau(PERMISSION_APPLICATION_ADVANCE)
        ho_so = self.get(ho_so_id)
        self.kiem_tra_pham_vi(ho_so)
        vi_tri = self._vi_tri_quan_li.tim(ho_so.vi_tri_id) if self._vi_tri_quan_li else None
        sap_tuyen = ho_so.giai_doan == STAGES[-2]
        if sap_tuyen and vi_tri is not None and self.so_da_tuyen(vi_tri.id) >= vi_tri.so_luong:
            raise LoiNghiepVu(
                f"Vị trí “{vi_tri.title}” đã tuyển đủ {vi_tri.so_luong} người, "
                "không thể tuyển thêm. Quản trị viên cần tăng số lượng tuyển trước."
            )
        new_giai_doan = ho_so.tien()
        self._luu()
        if sap_tuyen and vi_tri is not None and self.so_da_tuyen(vi_tri.id) >= vi_tri.so_luong:
            vi_tri.trang_thai = POSITION_STATUS[2]  # Đã đóng
            self._vi_tri_quan_li._luu()
        ghi_nhat_ky(
            getattr(getattr(self._xac_thuc, "nguoi_dung_hien_tai", None), "ten_dang_nhap", "system"),
            "CHUYỂN VÒNG",
            f"{ho_so.id} → {new_giai_doan}",
        )
        return ho_so, new_giai_doan

    def ghi_ket_qua(
        self,
        ho_so_id: str,
        result: str,
        ghi_chu: str = "",
        when: date | None = None,
    ) -> HoSoUngTuyen:
        """Ghi kết quả đánh giá cho vòng hiện tại; Không đạt → loại hồ sơ."""
        self._yeu_cau(PERMISSION_EVALUATION_MANAGE)
        ho_so = self.get(ho_so_id)
        self.kiem_tra_pham_vi(ho_so)
        ho_so.ghi_ket_qua(result, ghi_chu, when)
        self._luu()
        ghi_nhat_ky(
            getattr(getattr(self._xac_thuc, "nguoi_dung_hien_tai", None), "ten_dang_nhap", "system"),
            "KẾT QUẢ VÒNG",
            f"{ho_so.id} – {ho_so.giai_doan}: {result}",
        )
        return ho_so

    def so_da_tuyen(self, vi_tri_id: str) -> int:
        """Số người đã tuyển của vị trí (toàn hệ thống, không theo phạm vi)."""
        return sum(
            1 for muc in self._cac_muc
            if muc.vi_tri_id == vi_tri_id and muc.trang_thai == "Đã tuyển"
        )

    def tu_choi(self, ho_so_id: str, ly_do: str = "") -> HoSoUngTuyen:
        """Loại ứng viên (dùng cho nút *Loại ứng viên* trên Pipeline)."""
        self._yeu_cau(PERMISSION_APPLICATION_REJECT)
        ho_so = self.get(ho_so_id)
        self.kiem_tra_pham_vi(ho_so)
        ho_so.tu_choi(ly_do)
        self._luu()
        ghi_nhat_ky(
            getattr(getattr(self._xac_thuc, "nguoi_dung_hien_tai", None), "ten_dang_nhap", "system"),
            "LOẠI HỒ SƠ",
            f"{ho_so.id} – {ly_do or 'Không đạt yêu cầu'}",
        )
        return ho_so

    def xoa_ho_so(self, ho_so_id: str) -> HoSoUngTuyen:
        """Xóa một hồ sơ ứng tuyển kèm lịch phỏng vấn của nó.

        Nhân viên xóa được hồ sơ thuộc vị trí mình phụ trách, Quản trị viên xóa được mọi hồ sơ;
        riêng hồ sơ “Đã tuyển” không xóa được (giữ làm hồ sơ nhân sự).
        """
        self._yeu_cau(PERMISSION_APPLICATION_DELETE)
        ho_so = self.get(ho_so_id)
        self.kiem_tra_pham_vi(ho_so)
        if ho_so.trang_thai == "Đã tuyển":
            raise LoiNghiepVu("Không thể xóa hồ sơ đã tuyển (cần lưu lại làm hồ sơ nhân sự).")
        if self._phong_van_quan_li is not None:
            self._phong_van_quan_li.xoa_theo_ho_so(ho_so.id)
        self._cac_muc.remove(ho_so)
        self._luu()
        ghi_nhat_ky(
            getattr(getattr(self._xac_thuc, "nguoi_dung_hien_tai", None), "ten_dang_nhap", "system"),
            "XÓA HỒ SƠ",
            f"{ho_so.id} ({ho_so.trang_thai})",
        )
        return ho_so

    def reopen(self, ho_so_id: str) -> HoSoUngTuyen:
        """Mở lại hồ sơ đã kết thúc (chỉ admin)."""
        self._yeu_cau(PERMISSION_APPLICATION_REOPEN)
        ho_so = self.get(ho_so_id)
        ho_so.reopen()
        self._luu()
        ghi_nhat_ky(
            getattr(getattr(self._xac_thuc, "nguoi_dung_hien_tai", None), "ten_dang_nhap", "system"),
            "MỞ LẠI HỒ SƠ",
            f"{ho_so.id} – về {ho_so.giai_doan}",
        )
        return ho_so

    # ------------------------------------------------------------------
    def theo_vi_tri(self, vi_tri_id: str) -> list[HoSoUngTuyen]:
        vi_tri_id = (vi_tri_id or "").strip().upper()
        return [muc for muc in self.items if muc.vi_tri_id == vi_tri_id]

    def theo_ung_vien(self, ung_vien_id: str) -> list[HoSoUngTuyen]:
        ung_vien_id = (ung_vien_id or "").strip().upper()
        return [muc for muc in self.items if muc.ung_vien_id == ung_vien_id]

    def theo_giai_doan(self, giai_doan: str) -> list[HoSoUngTuyen]:
        return [muc for muc in self.items if muc.giai_doan == giai_doan]

    def hoat_dong_cac_ho_so(self) -> list[HoSoUngTuyen]:
        return [muc for muc in self.items if not muc.da_ket_thuc]

    def nhom_giai_doan(
        self,
        vi_tri_id: str = "",
        an_da_ket_thuc: bool = False,
    ) -> list[tuple[str, list[HoSoUngTuyen]]]:
        """Trả về [(stage, [hồ sơ]), ...] theo đúng thứ tự pipeline."""
        cac_ho_so = self.theo_vi_tri(vi_tri_id) if vi_tri_id else self.items
        if an_da_ket_thuc:
            cac_ho_so = [muc for muc in cac_ho_so if not muc.da_ket_thuc]
        groups = []
        for giai_doan in STAGES:
            items = [muc for muc in cac_ho_so if muc.giai_doan == giai_doan]
            groups.append((giai_doan, sorted(items, key=lambda ung_dung: ung_dung.ngay_ung_tuyen)))
        return groups

    def dem_theo_vi_tri(self, vi_tri_id: str) -> int:
        return len([muc for muc in self.theo_vi_tri(vi_tri_id) if not muc.da_ket_thuc])

    # ------------------------------------------------------------------
    def xoa_theo_vi_tri(self, vi_tri_id: str) -> int:
        """Xóa toàn bộ hồ sơ (và lịch phỏng vấn) của một vị trí. Dùng cho cascade."""
        removed = 0
        for ho_so in list(self._cac_muc):
            if ho_so.vi_tri_id != vi_tri_id.upper():
                continue
            if self._phong_van_quan_li is not None:
                self._phong_van_quan_li.xoa_theo_ho_so(ho_so.id)
            self._cac_muc.remove(ho_so)
            removed += 1
        if removed:
            self._luu()
        return removed

    def xoa_theo_ung_vien(self, ung_vien_id: str) -> int:
        """Xóa toàn bộ hồ sơ (và lịch phỏng vấn) của một ứng viên. Dùng cho cascade."""
        removed = 0
        for ho_so in list(self._cac_muc):
            if ho_so.ung_vien_id != ung_vien_id.upper():
                continue
            if self._phong_van_quan_li is not None:
                self._phong_van_quan_li.xoa_theo_ho_so(ho_so.id)
            self._cac_muc.remove(ho_so)
            removed += 1
        if removed:
            self._luu()
        return removed

    # ------------------------------------------------------------------
    def van_ban_lich_su(self, ho_so: HoSoUngTuyen) -> str:
        """Chuỗi mô tả lịch sử pipeline để hiển thị trong cửa sổ chi tiết."""
        from utils.kiem_tra_du_lieu import ngay_sang_chuoi

        cac_dong_van_ban = []
        for ban_ghi in ho_so.lich_su:
            ngay_van_ban = ngay_sang_chuoi(ban_ghi.date) or "—"
            ghi_chu = f" ({ban_ghi.ghi_chu})" if ban_ghi.ghi_chu else ""
            cac_dong_van_ban.append(f"{ngay_van_ban:>10}  {ban_ghi.giai_doan:<20} {ban_ghi.result}{ghi_chu}")
        return "\n".join(cac_dong_van_ban) if cac_dong_van_ban else "(Chưa có lịch sử)"

    def lay_hoac_none(self, ho_so_id: str) -> HoSoUngTuyen | None:
        try:
            return self.get(ho_so_id)
        except LoiKhongTimThay:
            return None

    @staticmethod
    def kiem_tra_giai_doan(giai_doan: str) -> str:
        if giai_doan not in STAGES:
            raise LoiKiemTra(f"Giai đoạn “{giai_doan}” không hợp lệ.")
        return giai_doan
