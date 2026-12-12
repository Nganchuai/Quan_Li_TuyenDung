"""``InterviewManager`` – đặt lịch, dời/hủy lịch và ghi đánh giá."""

from __future__ import annotations

from datetime import date, datetime

from hang_so import (
    INTERVIEW_STATUS_CANCELLED,
    INTERVIEW_STATUS_DONE,
    INTERVIEW_ROUNDS,
    INTERVIEW_STATUS_SCHEDULED,
    INTERVIEW_TYPE_ONLINE,
    MAX_SCORE,
    MIN_SCORE,
    PERMISSION_EVALUATION_MANAGE,
    PERMISSION_INTERVIEW_MANAGE,
    RESULT_FAIL,
    RESULT_PASS,
    STAGES,
)
from managers.quan_li_co_so import QuanLiCoSo
from models.danh_gia import DanhGia
from models.phong_van import PhongVan, PhongVanNgoaiTuyen, PhongVanTrucTuyen
from utils.ngoai_le import LoiNghiepVu, LoiTrungLap, LoiKiemTra
from utils.nhat_ky import ghi_nhat_ky
from utils.kiem_tra_du_lieu import (
    thoi_gian_sang_chuoi,
    doc_ngay_hoac_none,
    doc_thoi_gian,
    doc_so_thap,
)


class QuanLiPhongVan(QuanLiCoSo):
    MO_HINH = PhongVan
    TIEN_TO_MA = "INT"
    NHAN_THUC_THE = "lịch phỏng vấn"
    QUYEN_TAO = PERMISSION_INTERVIEW_MANAGE
    QUYEN_SUA = PERMISSION_INTERVIEW_MANAGE
    QUYEN_XOA = PERMISSION_INTERVIEW_MANAGE

    def __init__(self, kho, xac_thuc=None, quan_li_ho_so=None) -> None:
        super().__init__(kho, xac_thuc)
        self._ho_so_quan_li = quan_li_ho_so

    def gan_quan_li_ho_so(self, quan_li_ho_so) -> None:
        self._ho_so_quan_li = quan_li_ho_so

    def _bo_loc(self):
        if self._ten_pham_vi() is None or self._ho_so_quan_li is None:
            return None
        cac_ho_so = {ho_so.id for ho_so in self._ho_so_quan_li.items}
        return lambda phong_van: phong_van.ho_so_id in cac_ho_so

    def _kiem_tra_pham_vi_ho_so(self, ho_so_id: str) -> None:
        if self._ho_so_quan_li is not None:
            self._ho_so_quan_li.kiem_tra_pham_vi(self._ho_so_quan_li.get(ho_so_id))

    # ------------------------------------------------------------------
    def lich(
        self,
        ho_so_id: str,
        ten_vong: str,
        when,
        kind: str = INTERVIEW_TYPE_ONLINE,
        link_hop: str = "",
        phong: str = "",
        dia_chi: str = "",
        ghi_chu: str = "",
    ) -> PhongVan:
        """Đặt lịch phỏng vấn mới, có kiểm tra quá khứ và trùng lịch.

        Người phỏng vấn luôn là nhân viên phụ trách vị trí của hồ sơ (không nhập tay).
        """
        self._yeu_cau(PERMISSION_INTERVIEW_MANAGE)
        if self._ho_so_quan_li is None:
            raise LoiNghiepVu("Hệ thống chưa nạp dữ liệu hồ sơ ứng tuyển.")

        ho_so = self._ho_so_quan_li.get(ho_so_id)
        self._ho_so_quan_li.kiem_tra_pham_vi(ho_so)
        if ho_so.da_ket_thuc:
            raise LoiNghiepVu(
                f"Hồ sơ {ho_so.id} đã kết thúc ({ho_so.trang_thai}), "
                "không thể đặt lịch phỏng vấn."
            )

        moment = doc_thoi_gian(when, "Thời gian phỏng vấn", bat_buoc=True)
        if moment <= datetime.now():
            raise LoiNghiepVu(
                "Không thể đặt lịch phỏng vấn trong quá khứ. "
                "Vui lòng chọn thời điểm sau thời điểm hiện tại."
            )

        ten_vong = (ten_vong or ho_so.giai_doan).strip()
        if ten_vong not in STAGES:
            raise LoiKiemTra(f"Vòng phỏng vấn không hợp lệ: “{ten_vong}”.")
        # Chỉ phỏng vấn đúng vòng hiện tại: không bỏ qua Sàng lọc / vòng 1.
        if ho_so.giai_doan not in INTERVIEW_ROUNDS:
            raise LoiNghiepVu(
                f"Hồ sơ {ho_so.id} đang ở giai đoạn “{ho_so.giai_doan}”, không có vòng phỏng vấn. "
                f"Các vòng phỏng vấn: {', '.join(INTERVIEW_ROUNDS)} "
                "(hồ sơ mới cần chuyển sang “Sàng lọc hồ sơ” trên tab Pipeline trước)."
            )
        if ten_vong != ho_so.giai_doan:
            raise LoiNghiepVu(
                f"Hồ sơ {ho_so.id} đang ở vòng “{ho_so.giai_doan}”, chỉ đặt lịch được cho vòng này "
                f"(không đặt “{ten_vong}”)."
            )
        nguoi_phong_van = self.ten_nguoi_phong_van(ho_so.id)
        if not nguoi_phong_van:
            raise LoiNghiepVu(
                f"Vị trí {ho_so.vi_tri_id} chưa giao cho nhân viên tuyển dụng nào nên chưa có "
                "người phỏng vấn. Quản trị viên cần giao vị trí trước."
            )

        self._kiem_tra_duplicate_vong(ho_so.id, ten_vong)

        chung = dict(
            ho_so_id=ho_so.id,
            ten_vong=ten_vong,
            when=moment,
            nguoi_phong_van=nguoi_phong_van,
            trang_thai=INTERVIEW_STATUS_SCHEDULED,
            ghi_chu=ghi_chu,
        )
        if kind == INTERVIEW_TYPE_ONLINE:
            phong_van: PhongVan = PhongVanTrucTuyen(link_hop=link_hop, **chung)
        else:
            phong_van = PhongVanNgoaiTuyen(phong=phong, dia_chi=dia_chi, **chung)

        phong_van.kiem_tra_hop_le()
        self._kiem_tra_conflict(phong_van)
        self.add(phong_van)
        return phong_van

    # ------------------------------------------------------------------
    def reschedule(self, phong_van_id: str, when) -> PhongVan:
        """Dời lịch sang thời điểm khác."""
        self._yeu_cau(PERMISSION_INTERVIEW_MANAGE)
        phong_van = self.get(phong_van_id)
        self._kiem_tra_pham_vi_ho_so(phong_van.ho_so_id)
        if phong_van.la_da_huy:
            raise LoiNghiepVu("Lịch phỏng vấn này đã bị hủy, không thể dời.")
        if phong_van.trang_thai == INTERVIEW_STATUS_DONE:
            raise LoiNghiepVu("Buổi phỏng vấn đã hoàn thành, không thể dời lịch.")

        moment = doc_thoi_gian(when, "Thời gian phỏng vấn", bat_buoc=True)
        if moment <= datetime.now():
            raise LoiNghiepVu("Thời gian mới phải ở tương lai.")

        original = phong_van.when
        phong_van.when = moment
        try:
            self._kiem_tra_conflict(phong_van)
        except LoiNghiepVu:
            phong_van.when = original
            raise

        phong_van.trang_thai = INTERVIEW_STATUS_SCHEDULED
        self.update(phong_van)
        return phong_van

    def huy(self, phong_van_id: str, ly_do: str = "") -> PhongVan:
        """Hủy một buổi phỏng vấn."""
        self._yeu_cau(PERMISSION_INTERVIEW_MANAGE)
        phong_van = self.get(phong_van_id)
        self._kiem_tra_pham_vi_ho_so(phong_van.ho_so_id)
        if phong_van.la_da_huy:
            raise LoiNghiepVu("Lịch này đã được hủy trước đó.")
        phong_van.trang_thai = INTERVIEW_STATUS_CANCELLED
        if ly_do:
            phong_van.ghi_chu = ly_do
        self.update(phong_van)
        return phong_van

    # ------------------------------------------------------------------
    def luu_danh_gia(
        self,
        phong_van_id: str,
        diem,
        binh_luan: str,
        result: str,
        nguoi_danh_gia: str = "",
    ) -> PhongVan:
        """Lưu đánh giá; tự cập nhật kết quả vòng và loại hồ sơ nếu Không đạt."""
        self._yeu_cau(PERMISSION_EVALUATION_MANAGE)
        phong_van = self.get(phong_van_id)
        self._kiem_tra_pham_vi_ho_so(phong_van.ho_so_id)
        if phong_van.la_da_huy:
            raise LoiNghiepVu("Lịch phỏng vấn đã bị hủy, không thể nhập đánh giá.")
        if phong_van.when and phong_van.when > datetime.now():
            raise LoiNghiepVu(
                f"Buổi phỏng vấn {phong_van.id} chưa diễn ra "
                f"({thoi_gian_sang_chuoi(phong_van.when)}), chưa thể nhập đánh giá."
            )
        ho_so = self._ho_so_quan_li.get(phong_van.ho_so_id) if self._ho_so_quan_li else None
        if ho_so is not None and not ho_so.da_ket_thuc and ho_so.giai_doan != phong_van.ten_vong:
            # Đánh giá vòng cũ sẽ ghi nhầm kết quả sang vòng hiện tại của hồ sơ.
            raise LoiNghiepVu(
                f"Hồ sơ {ho_so.id} đã sang vòng “{ho_so.giai_doan}”; không sửa được đánh giá "
                f"của vòng “{phong_van.ten_vong}” nữa."
            )

        diem_gia_tri = doc_so_thap(diem, "Điểm đánh giá", MIN_SCORE, MAX_SCORE)
        if result not in (RESULT_PASS, RESULT_FAIL):
            raise LoiKiemTra("Kết quả đánh giá chỉ có thể là Đạt hoặc Không đạt.")

        nguoi_dung = getattr(self._xac_thuc, "nguoi_dung_hien_tai", None)
        nguoi_danh_gia = (nguoi_danh_gia or getattr(nguoi_dung, "ho_ten", "") or
                     getattr(nguoi_dung, "ten_dang_nhap", "")).strip()

        danh_gia = DanhGia(
            phong_van_id=phong_van.id,
            diem=diem_gia_tri,
            binh_luan=binh_luan,
            result=result,
            nguoi_danh_gia=nguoi_danh_gia,
        )
        danh_gia.kiem_tra_hop_le()
        phong_van.danh_gia = danh_gia
        phong_van.trang_thai = INTERVIEW_STATUS_DONE
        self._luu()

        if self._ho_so_quan_li is not None:
            try:
                self._ho_so_quan_li.ghi_ket_qua(
                    phong_van.ho_so_id,
                    result,
                    ghi_chu=f"{phong_van.ten_vong}: {binh_luan}".strip(": "),
                    when=(phong_van.when.date() if phong_van.when else date.today()),
                )
            except LoiNghiepVu as exc:
                # Hồ sơ đã kết thúc: vẫn giữ đánh giá của buổi phỏng vấn.
                self._nhat_ky.warning("Không cập nhật được hồ sơ %s: %s",
                                     phong_van.ho_so_id, exc)

        ghi_nhat_ky(
            getattr(nguoi_dung, "ten_dang_nhap", "system"),
            "ĐÁNH GIÁ",
            f"{phong_van.id} – {diem_gia_tri:g}/10 – {result}",
        )
        return phong_van

    # ------------------------------------------------------------------
    def theo_ho_so(self, ho_so_id: str) -> list[PhongVan]:
        items = [muc for muc in self._cac_muc if muc.ho_so_id == ho_so_id.upper()]
        return sorted(items, key=lambda muc: muc.when or datetime.min)

    def theo_vi_tri(self, vi_tri_id: str) -> list[PhongVan]:
        if self._ho_so_quan_li is None:
            return []
        ung_dung_ids = {
            ho_so.id
            for ho_so in self._ho_so_quan_li.theo_vi_tri(vi_tri_id)
        }
        return [muc for muc in self._cac_muc if muc.ho_so_id in ung_dung_ids]

    def filter(
        self,
        ngay_from=None,
        ngay_to=None,
        vi_tri_id: str = "",
        tu_khoa: str = "",
    ) -> list[PhongVan]:
        """Lọc lịch theo khoảng ngày, vị trí và từ khóa (người PV/giai đoạn)."""
        bat_dau = doc_ngay_hoac_none(ngay_from)
        ket_thuc = doc_ngay_hoac_none(ngay_to)
        vi_tri_ung_dung_ids = None
        if vi_tri_id:
            if self._ho_so_quan_li is None:
                vi_tri_ung_dung_ids = set()
            else:
                vi_tri_ung_dung_ids = {
                    ho_so.id
                    for ho_so in self._ho_so_quan_li.theo_vi_tri(vi_tri_id)
                }

        needle = (tu_khoa or "").strip().lower()
        cac_ket_qua = []
        for phong_van in self.items:
            if vi_tri_ung_dung_ids is not None and phong_van.ho_so_id not in vi_tri_ung_dung_ids:
                continue
            if phong_van.when:
                if bat_dau and phong_van.when.date() < bat_dau:
                    continue
                if ket_thuc and phong_van.when.date() > ket_thuc:
                    continue
            if needle:
                haystack = f"{phong_van.nguoi_phong_van} {phong_van.ten_vong} {phong_van.trang_thai}".lower()
                if needle not in haystack:
                    continue
            cac_ket_qua.append(phong_van)
        return sorted(cac_ket_qua, key=lambda muc: muc.when or datetime.min)

    def sap_toi(self, days: int = 7) -> list[PhongVan]:
        now = datetime.now()
        limit = datetime.fromordinal(now.toordinal() + max(0, days))
        return sorted(
            (
                muc
                for muc in self.items
                if muc.when and now <= muc.when <= limit and not muc.la_da_huy
            ),
            key=lambda muc: muc.when,
        )

    def hom_nay(self) -> list[PhongVan]:
        """Lịch chưa hủy, chưa đánh giá trong ngày hôm nay (theo phạm vi người dùng)."""
        hom_nay = date.today()
        return sorted(
            (muc for muc in self.items
             if muc.when and muc.when.date() == hom_nay and not muc.la_da_huy and not muc.danh_gia),
            key=lambda muc: muc.when,
        )

    def cac_nguoi_phong_van(self) -> list[str]:
        cac_ten = {muc.nguoi_phong_van for muc in self._cac_muc if muc.nguoi_phong_van}
        return sorted(cac_ten)

    def ten_nguoi_phong_van(self, ho_so_id: str) -> str:
        """Họ tên nhân viên phụ trách vị trí của hồ sơ; "" nếu vị trí chưa giao."""
        ho_so = self._ho_so_quan_li.tim(ho_so_id) if self._ho_so_quan_li else None
        quan_li_vi_tri = getattr(self._ho_so_quan_li, "_vi_tri_quan_li", None)
        vi_tri = quan_li_vi_tri.tim(ho_so.vi_tri_id) if ho_so and quan_li_vi_tri else None
        if vi_tri is None or not vi_tri.nguoi_phu_trach:
            return ""
        nguoi_dung = self._xac_thuc.tim(vi_tri.nguoi_phu_trach) if self._xac_thuc else None
        return nguoi_dung.ten_hien_thi if nguoi_dung else ""

    def dong_bo_nguoi_phong_van(self, vi_tri_id: str) -> int:
        """Vị trí đổi người phụ trách: các lịch chưa diễn ra chuyển sang người mới."""
        thay_doi = 0
        for phong_van in self.theo_vi_tri(vi_tri_id):
            if phong_van.la_da_huy or phong_van.danh_gia is not None:
                continue  # lịch đã hủy/đã đánh giá giữ nguyên người đã phỏng vấn
            ten = self.ten_nguoi_phong_van(phong_van.ho_so_id)
            if ten and phong_van.nguoi_phong_van != ten:
                phong_van.nguoi_phong_van = ten
                thay_doi += 1
        if thay_doi:
            self._luu()
        return thay_doi

    # ------------------------------------------------------------------
    def _ung_vien_cua(self, ho_so_id: str) -> str:
        ho_so = self._ho_so_quan_li.tim(ho_so_id) if self._ho_so_quan_li else None
        return ho_so.ung_vien_id if ho_so else ""

    def _kiem_tra_conflict(self, phong_van: PhongVan) -> None:
        ung_vien_id = self._ung_vien_cua(phong_van.ho_so_id)
        for existing in self._cac_muc:
            if (
                ung_vien_id
                and existing.trung_gio(phong_van)
                and self._ung_vien_cua(existing.ho_so_id) == ung_vien_id
            ):
                raise LoiNghiepVu(
                    "Trùng lịch: ứng viên này đã có buổi phỏng vấn khác lúc "
                    f"{thoi_gian_sang_chuoi(existing.when)} (mã {existing.id}).\n"
                    "Vui lòng chọn giờ khác."
                )
            if existing.trung(phong_van):
                raise LoiNghiepVu(
                    "Trùng lịch: người phỏng vấn "
                    f"“{phong_van.nguoi_phong_van}” đã có lịch vào "
                    f"{thoi_gian_sang_chuoi(existing.when)} (mã {existing.id}).\n"
                    "Vui lòng chọn giờ khác hoặc người phỏng vấn khác."
                )

    def _kiem_tra_duplicate_vong(self, ho_so_id: str, ten_vong: str) -> None:
        for existing in self._cac_muc:
            if (
                existing.ho_so_id == ho_so_id
                and existing.ten_vong == ten_vong
                and not existing.la_da_huy
            ):
                raise LoiTrungLap(
                    f"Hồ sơ này đã có lịch “{ten_vong}” (mã {existing.id}, "
                    f"{thoi_gian_sang_chuoi(existing.when)}). "
                    "Hãy dời lịch cũ hoặc hủy trước khi tạo lịch mới."
                )

    def xoa_theo_ho_so(self, ho_so_id: str) -> int:
        """Xóa lịch của một hồ sơ (dùng khi xóa hồ sơ/ứng viên/vị trí)."""
        removed = 0
        for phong_van in list(self._cac_muc):
            if phong_van.ho_so_id == ho_so_id.upper():
                self._cac_muc.remove(phong_van)
                removed += 1
        if removed:
            self._luu()
        return removed
