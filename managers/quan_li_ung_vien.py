"""``CandidateManager`` – quản lý ứng viên."""

from __future__ import annotations

import difflib
import os
import shutil

import cau_hinh
from hang_so import (
    PERMISSION_CANDIDATE_CREATE,
    PERMISSION_CANDIDATE_DELETE,
    PERMISSION_CANDIDATE_EDIT,
    QUYEN_XEM_TAT_CA,
)
from managers.quan_li_co_so import QuanLiCoSo
from models.ung_vien import UngVien
from utils.ngoai_le import LoiKiemTra, LoiNghiepVu, TuChoiQuyen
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

    def _bo_loc(self):
        """Nhân viên thấy ứng viên có hồ sơ thuộc vị trí mình phụ trách,
        cùng ứng viên chưa ứng tuyển vị trí nào (kho ứng viên chung)."""
        if self._ten_pham_vi() is None or self._ho_so_quan_li is None:
            return None
        cua_toi = {ho_so.ung_vien_id for ho_so in self._ho_so_quan_li.items}
        co_ho_so = {ho_so.ung_vien_id for ho_so in self._ho_so_quan_li._cac_muc}
        return lambda ung_vien: ung_vien.id in cua_toi or ung_vien.id not in co_ho_so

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
        for ung_vien in self.items:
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
        mapping = {chuan_hoa_van_ban(muc.ho_ten): muc for muc in self.items}
        matches = difflib.get_close_matches(needle, list(mapping.keys()), n=limit, cutoff=0.5)
        return [mapping[name] for name in matches]

    def all_cac_ky_nang(self) -> list[str]:
        cac_ky_nang: set[str] = set()
        for ung_vien in self.items:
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
        self.kiem_tra_pham_vi(ung_vien)
        if self._ho_so_quan_li is not None:
            tat_ca = [h for h in self._ho_so_quan_li._cac_muc if h.ung_vien_id == ung_vien.id]
            if any(h.trang_thai == "Đã tuyển" for h in tat_ca):
                raise TuChoiQuyen(
                    f"Ứng viên “{ung_vien.ho_ten}” đã được tuyển, không xóa được (giữ làm hồ sơ nhân sự)."
                )
            # Nhân viên không được xóa dây chuyền hồ sơ thuộc vị trí của người khác.
            cua_toi = {h.id for h in self._ho_so_quan_li.items}
            if not self._xac_thuc.co_quyen(QUYEN_XEM_TAT_CA) and any(h.id not in cua_toi for h in tat_ca):
                raise TuChoiQuyen(
                    f"Ứng viên “{ung_vien.ho_ten}” còn hồ sơ ở vị trí của nhân viên khác; "
                    "chỉ Quản trị viên xóa được."
                )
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
        self._xoa_tep_cv(ung_vien.id)

    # ------------------------------------------------------------------ CV
    # CV chọn từ máy (đường dẫn tuyệt đối) được chép vào data/cv/<mã ứng viên>.<đuôi>;
    # trong JSON chỉ lưu đường dẫn tương đối "cv/..." để sao lưu/chuyển máy vẫn mở được.
    def add(self, muc, he_thong: bool = False):
        can_chep = self._can_chep_cv(muc.duong_dan_cv)
        if can_chep:
            self.kiem_tra_tep_cv(muc.duong_dan_cv)
        muc = super().add(muc, he_thong=he_thong)
        if can_chep:
            self._chep_cv(muc)
            self._luu()
        return muc

    def update(self, muc, he_thong: bool = False):
        if self._can_chep_cv(muc.duong_dan_cv):
            if not he_thong:
                self._yeu_cau(self.QUYEN_SUA)
            self.kiem_tra_tep_cv(muc.duong_dan_cv)
            self._chep_cv(muc)
        return super().update(muc, he_thong=he_thong)

    @staticmethod
    def _can_chep_cv(duong_dan: str) -> bool:
        return bool(duong_dan) and os.path.isabs(duong_dan)

    @staticmethod
    def kiem_tra_tep_cv(duong_dan: str) -> None:
        """CV phải tồn tại, là PDF/Word và không quá dung lượng cho phép."""
        if not os.path.isfile(duong_dan):
            raise LoiKiemTra(f"Không tìm thấy tệp CV: {duong_dan}")
        if os.path.splitext(duong_dan)[1].lower() not in cau_hinh.CV_DUOI_HOP_LE:
            raise LoiKiemTra("CV phải là tệp PDF hoặc Word (.pdf, .doc, .docx).")
        if os.path.getsize(duong_dan) > cau_hinh.CV_DUNG_LUONG_TOI_DA_MB * 1024 * 1024:
            raise LoiKiemTra(f"Tệp CV vượt quá {cau_hinh.CV_DUNG_LUONG_TOI_DA_MB} MB.")

    def _chep_cv(self, ung_vien) -> None:
        nguon = os.path.abspath(ung_vien.duong_dan_cv)
        ten = f"{ung_vien.id}{os.path.splitext(nguon)[1].lower()}"
        dich = os.path.join(cau_hinh.THU_MUC_CV, ten)
        if os.path.normcase(nguon) != os.path.normcase(os.path.abspath(dich)):
            os.makedirs(cau_hinh.THU_MUC_CV, exist_ok=True)
            self._xoa_tep_cv(ung_vien.id)  # bỏ CV cũ (có thể khác đuôi)
            shutil.copy2(nguon, dich)
        ung_vien.duong_dan_cv = f"cv/{ten}"

    @staticmethod
    def duong_dan_tep_cv(ung_vien) -> str:
        """Đường dẫn đầy đủ tới tệp CV đã lưu; "" nếu ứng viên chưa có CV."""
        duong_dan = ung_vien.duong_dan_cv if ung_vien else ""
        if not duong_dan:
            return ""
        return os.path.normpath(duong_dan if os.path.isabs(duong_dan)
                                else os.path.join(cau_hinh.THU_MUC_DU_LIEU, duong_dan))

    @staticmethod
    def _xoa_tep_cv(ung_vien_id: str) -> None:
        for duoi in cau_hinh.CV_DUOI_HOP_LE:
            duong_dan = os.path.join(cau_hinh.THU_MUC_CV, f"{ung_vien_id}{duoi}")
            try:
                if os.path.exists(duong_dan):
                    os.remove(duong_dan)
            except OSError:
                pass
