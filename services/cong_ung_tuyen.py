"""``ApplicationPortal`` – tiếp nhận hồ sơ do chính người ứng tuyển nộp (công khai).

Cổng ứng tuyển chạy **không cần đăng nhập**: ứng viên chọn vị trí đang mở, điền
đầy đủ thông tin liên hệ (họ tên, email, số điện thoại, ngày sinh, kỹ năng) rồi
gửi. Hồ sơ được tạo ở giai đoạn đầu của pipeline và xuất hiện ngay trong hệ thống.

Toàn bộ kiểm tra dữ liệu nằm ở tầng dịch vụ này (không tin tưởng giao diện), và
được ghi xuống JSON qua các manager với cờ ``system=True``.
"""

from __future__ import annotations

from datetime import date

from hang_so import MAX_AGE, MIN_AGE, SOURCE_PORTAL, STAGES
from models.ung_vien import UngVien
from utils.ngoai_le import LoiNghiepVu, LoiKiemTra
from utils.nhat_ky import ghi_nhat_ky
from utils.kiem_tra_du_lieu import (
    tinh_tuoi,
    la_email_hop_le,
    la_ho_ten_hop_le,
    la_dien_thoai_hop_le,
)


class CongUngTuyen:
    """Nghiệp vụ của cổng ứng tuyển công khai."""

    DO_DAI_GHI_CHU_TOI_THIEU = 0  # ghi chú không bắt buộc

    def __init__(self, quan_li_ung_vien, quan_li_ho_so, quan_li_vi_tri) -> None:
        self._cac_ung_vien = quan_li_ung_vien
        self._cac_ho_so = quan_li_ho_so
        self._cac_vi_tri = quan_li_vi_tri

    # ------------------------------------------------------------------
    # Dữ liệu cho giao diện
    # ------------------------------------------------------------------
    def mo_vi_tri(self) -> list:
        """Danh sách vị trí còn nhận hồ sơ (đang tuyển và chưa quá hạn)."""
        cac_vi_tri = [muc for muc in self._cac_vi_tri.items if muc.dang_mo()]
        return sorted(cac_vi_tri, key=lambda muc: muc.id)

    def vi_tri_chi_tiet(self, vi_tri) -> str:
        """Mô tả ngắn gọn một vị trí để hiển thị ở cột trái."""
        if vi_tri is None:
            return ""
        requirements = ", ".join(sorted(vi_tri.requirements)) or "Không yêu cầu cụ thể"
        con_lai = vi_tri.con_lai_cac_ngay()
        if con_lai is None:
            han_chot = "Không giới hạn"
        elif con_lai < 0:
            han_chot = "Đã hết hạn"
        else:
            han_chot = f"{vi_tri.han_chot:%d/%m/%Y} (còn {con_lai} ngày)"
        kinh_nghiem = (
            f"{vi_tri.so_nam_kinh_nghiem_toi_thieu} năm" if vi_tri.so_nam_kinh_nghiem_toi_thieu else "Không yêu cầu"
        )
        cac_dong_van_ban = [
            f"{vi_tri.id} – {vi_tri.title}",
            f"Phòng ban: {vi_tri.phong_ban}",
            f"Số lượng cần tuyển: {vi_tri.so_luong}",
            f"Mức lương: {vi_tri.luong_khoang_van_ban}",
            f"Hạn nộp: {han_chot}",
            f"Kinh nghiệm tối thiểu: {kinh_nghiem}",
            f"Yêu cầu: {requirements}",
        ]
        if vi_tri.mo_ta:
            cac_dong_van_ban += ["", vi_tri.mo_ta]
        return "\n".join(cac_dong_van_ban)

    # ------------------------------------------------------------------
    # Kiểm tra điều kiện xét duyệt
    # ------------------------------------------------------------------
    def _vi_tri_of(self, du_lieu: dict):
        vi_tri_id = str(du_lieu.get("position_id") or "").strip().upper()
        if not vi_tri_id:
            return None
        vi_tri = self._cac_vi_tri.tim(vi_tri_id)
        if vi_tri is None or not vi_tri.dang_mo():
            return None
        return vi_tri

    def _duplicate_ho_so(self, du_lieu: dict):
        """Hồ sơ đã tồn tại của cùng email cho cùng vị trí (nếu có)."""
        vi_tri = self._vi_tri_of(du_lieu)
        email = str(du_lieu.get("email") or "").strip().lower()
        if vi_tri is None or not email:
            return None
        for ung_vien in self._cac_ung_vien.tim_theo_email(email):
            for ho_so in self._cac_ho_so.theo_ung_vien(ung_vien.id):
                if ho_so.vi_tri_id == vi_tri.id:
                    return ho_so
        return None

    # ------------------------------------------------------------------
    def dieukien(self, du_lieu: dict) -> list[dict]:
        """Danh sách điều kiện kèm trạng thái để giao diện hiển thị dấu ✔/✖."""
        vi_tri = self._vi_tri_of(du_lieu)
        ho_ten = str(du_lieu.get("full_name") or "").strip()
        email = str(du_lieu.get("email") or "").strip()
        dien_thoai = str(du_lieu.get("phone") or "").strip()
        ngay_sinh = du_lieu.get("birth_date")
        cac_ky_nang = [muc for muc in (du_lieu.get("skills") or []) if str(muc).strip()]
        duplicate = self._duplicate_ho_so(du_lieu)

        tuoi = tinh_tuoi(ngay_sinh) if isinstance(ngay_sinh, date) else None
        sinh_ok = tuoi is not None and MIN_AGE <= tuoi <= MAX_AGE

        checks = [
            {
                "key": "position",
                "label": "Chọn vị trí đang tuyển",
                "ok": vi_tri is not None,
                "hint": "Chọn một vị trí còn nhận hồ sơ ở cột bên trái.",
            },
            {
                "key": "full_name",
                "label": "Họ và tên hợp lệ",
                "ok": la_ho_ten_hop_le(ho_ten),
                "hint": "VD: Nguyễn Văn An (chỉ chữ cái, khoảng trắng).",
            },
            {
                "key": "email",
                "label": "Email liên hệ hợp lệ",
                "ok": la_email_hop_le(email),
                "hint": "VD: an.nguyen@gmail.com – dùng để liên hệ lại.",
            },
            {
                "key": "phone",
                "label": "Số điện thoại hợp lệ",
                "ok": la_dien_thoai_hop_le(dien_thoai),
                "hint": "10 số, bắt đầu bằng 03/05/07/08/09.",
            },
            {
                "key": "birth_date",
                "label": f"Ngày sinh ({MIN_AGE}–{MAX_AGE} tuổi)",
                "ok": sinh_ok,
                "hint": "Nhập theo dạng dd/mm/yyyy.",
            },
            {
                "key": "skills",
                "label": "Có ít nhất một kỹ năng",
                "ok": bool(cac_ky_nang),
                "hint": "Cách nhau bằng dấu phẩy, VD: Python, SQL, Giao tiếp.",
            },
            {
                "key": "duplicate",
                "label": "Email chưa ứng tuyển vị trí này",
                "ok": duplicate is None,
                "hint": (
                    f"Email này đã có hồ sơ {duplicate.id} cho vị trí đã chọn."
                    if duplicate is not None
                    else "Mỗi email chỉ ứng tuyển một lần cho một vị trí."
                ),
            },
        ]
        return checks

    def du_dieu_kien(self, du_lieu: dict) -> bool:
        return all(muc["ok"] for muc in self.dieukien(du_lieu))

    # ------------------------------------------------------------------
    # Gửi hồ sơ
    # ------------------------------------------------------------------
    def nop(self, du_lieu: dict, dong_y: bool = True) -> tuple[UngVien, object]:
        """Tạo (hoặc dùng lại) ứng viên và hồ sơ ứng tuyển; trả về (ứng viên, hồ sơ)."""
        if not dong_y:
            raise LoiKiemTra(
                "Vui lòng xác nhận thông tin đã khai là đúng sự thật trước khi gửi hồ sơ."
            )

        checks = self.dieukien(du_lieu)
        missing = [muc for muc in checks if not muc["ok"]]
        if missing:
            cac_chi_tiet = "\n".join(f"• {muc['label']}: {muc['hint']}" for muc in missing)
            raise LoiKiemTra("Hồ sơ chưa đủ điều kiện để xét duyệt:\n" + cac_chi_tiet)

        vi_tri = self._vi_tri_of(du_lieu)
        if vi_tri is None:
            raise LoiNghiepVu("Vị trí đã chọn không còn nhận hồ sơ. Vui lòng chọn vị trí khác.")

        ho_ten = str(du_lieu.get("full_name") or "").strip()
        email = str(du_lieu.get("email") or "").strip().lower()
        dien_thoai = str(du_lieu.get("phone") or "").replace(" ", "").strip()
        ngay_sinh = du_lieu.get("birth_date")
        cac_ky_nang = [str(muc).strip() for muc in (du_lieu.get("skills") or []) if str(muc).strip()]
        ghi_chu = str(du_lieu.get("note") or "").strip()
        duong_dan_cv = str(du_lieu.get("cv_path") or "").strip()

        existing = self._cac_ung_vien.tim_theo_email(email)
        if existing:
            ung_vien = existing[0]
            # Cập nhật thông tin liên hệ mới nhất do ứng viên tự khai.
            ung_vien.ho_ten = ho_ten
            ung_vien.dien_thoai = dien_thoai
            ung_vien.ngay_sinh = ngay_sinh
            ung_vien.cac_ky_nang = set(ung_vien.cac_ky_nang) | set(cac_ky_nang)
            if duong_dan_cv:
                ung_vien.duong_dan_cv = duong_dan_cv
            if ghi_chu:
                ung_vien.ghi_chu = ghi_chu
            ung_vien.kiem_tra_hop_le()
            self._cac_ung_vien.update(ung_vien, he_thong=True)
        else:
            ung_vien = UngVien(
                ho_ten=ho_ten,
                email=email,
                dien_thoai=dien_thoai,
                ngay_sinh=ngay_sinh,
                nguon=SOURCE_PORTAL,
                cac_ky_nang=cac_ky_nang,
                duong_dan_cv=duong_dan_cv,
                ghi_chu=ghi_chu,
            )
            ung_vien.kiem_tra_hop_le()
            self._cac_ung_vien.add(ung_vien, he_thong=True)

        ho_so = self._cac_ho_so.tao_ho_so(
            ung_vien.id,
            vi_tri.id,
            he_thong=True,
        )
        ban_ghi = ho_so.ban_ghi_hien_tai
        if ban_ghi is not None:
            ban_ghi.ghi_chu = "Ứng viên nộp qua cổng ứng tuyển"

        ghi_nhat_ky(
            "portal",
            "NỘP HỒ SƠ",
            f"{ho_so.id} – {ung_vien.ho_ten} → {vi_tri.title}",
        )
        return ung_vien, ho_so

    # ------------------------------------------------------------------
    def dong_tom_tat(self, ho_so) -> str:
        """Câu xác nhận hiển thị sau khi gửi hồ sơ."""
        vi_tri = self._cac_vi_tri.tim(ho_so.vi_tri_id)
        title = vi_tri.title if vi_tri else ho_so.vi_tri_id
        return (
            f"Đã gửi hồ sơ thành công!\n\n"
            f"Mã hồ sơ: {ho_so.id}\n"
            f"Vị trí: {title}\n"
            f"Trạng thái: {STAGES[0]} – chờ bộ phận tuyển dụng xét duyệt.\n\n"
            f"Bộ phận tuyển dụng sẽ liên hệ với bạn qua email hoặc số điện thoại đã cung cấp."
        )


__all__ = ["CongUngTuyen"]
