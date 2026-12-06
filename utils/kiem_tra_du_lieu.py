"""Kiểm tra dữ liệu bằng regex và các hàm chuyển đổi/định dạng dùng chung."""

from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime, timedelta

from hang_so import (
    DATE_FORMAT_DISPLAY,
    DATE_PATTERN,
    EMAIL_PATTERN,
    ENTITY_ID_PATTERN,
    FULLNAME_PATTERN,
    MAX_AGE,
    MIN_AGE,
    PHONE_PATTERN,
    USERNAME_PATTERN,
)
from utils.ngoai_le import LoiKiemTra

# --------------------------------------------------------------------------
# Chuỗi tiếng Việt
# --------------------------------------------------------------------------


def bo_dau(text: str) -> str:
    """Bỏ dấu tiếng Việt: "Nguyễn Văn An" -> "Nguyen Van An"."""
    if not text:
        return ""
    text = text.replace("đ", "d").replace("Đ", "D")
    normalized = unicodedata.normalize("NFD", text)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def chuan_hoa_van_ban(text: str) -> str:
    """Chuẩn hóa để tìm kiếm: bỏ dấu, chữ thường, gộp khoảng trắng."""
    return " ".join(bo_dau(str(text or "")).lower().split())


def ki_tu_dau(ho_ten: str) -> str:
    """Lấy chữ cái đầu của từ cuối cùng (dùng cho avatar CandidateCard)."""
    parts = [part for part in str(ho_ten or "").split() if part]
    if not parts:
        return "?"
    return parts[-1][0].upper()


def cat_ngan(text: str, length: int = 40) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= length else text[: length - 1] + "…"


# --------------------------------------------------------------------------
# Regex – hàm kiểm tra nhanh (trả về bool)
# --------------------------------------------------------------------------


def la_email_hop_le(gia_tri: str) -> bool:
    return bool(re.fullmatch(EMAIL_PATTERN, (gia_tri or "").strip()))


def la_dien_thoai_hop_le(gia_tri: str) -> bool:
    return bool(re.fullmatch(PHONE_PATTERN, (gia_tri or "").replace(" ", "").strip()))


def la_ten_dang_nhap_hop_le(gia_tri: str) -> bool:
    return bool(re.fullmatch(USERNAME_PATTERN, (gia_tri or "").strip()))


def la_ho_ten_hop_le(gia_tri: str) -> bool:
    return bool(re.fullmatch(FULLNAME_PATTERN, " ".join((gia_tri or "").split())))


def la_ma_hop_le(gia_tri: str) -> bool:
    return bool(re.fullmatch(ENTITY_ID_PATTERN, (gia_tri or "").strip().upper()))


def la_ngay_hop_le(gia_tri: str) -> bool:
    return bool(re.fullmatch(DATE_PATTERN, (gia_tri or "").strip()))


# --------------------------------------------------------------------------
# Regex – hàm kiểm tra có ném ngoại lệ (dùng trước khi lưu)
# --------------------------------------------------------------------------


def kiem_tra_email(gia_tri: str, truong: str = "Email") -> str:
    gia_tri = (gia_tri or "").strip().lower()
    if not gia_tri:
        raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
    if not la_email_hop_le(gia_tri):
        raise LoiKiemTra(
            f"{truong} không hợp lệ. Vui lòng nhập đúng dạng ten@tenmien.com "
            "(VD: an.nguyen@gmail.com)."
        )
    return gia_tri


def kiem_tra_dien_thoai(gia_tri: str, truong: str = "Số điện thoại") -> str:
    gia_tri = (gia_tri or "").replace(" ", "").strip()
    if not gia_tri:
        raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
    if not la_dien_thoai_hop_le(gia_tri):
        raise LoiKiemTra(
            f"{truong} không hợp lệ. Vui lòng nhập 10 số bắt đầu bằng 03/05/07/08/09 "
            "hoặc +84 (VD: 0901234567)."
        )
    return gia_tri


def kiem_tra_ho_ten(gia_tri: str, truong: str = "Họ tên") -> str:
    gia_tri = " ".join((gia_tri or "").split())
    if not gia_tri:
        raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
    if not la_ho_ten_hop_le(gia_tri):
        raise LoiKiemTra(
            f"{truong} chỉ được chứa chữ cái, khoảng trắng, dấu gạch ngang và "
            "không chứa chữ số (VD: Nguyễn Văn An)."
        )
    return gia_tri


def kiem_tra_ten_dang_nhap(gia_tri: str) -> str:
    gia_tri = (gia_tri or "").strip()
    if not gia_tri:
        raise LoiKiemTra("Vui lòng nhập tên đăng nhập.")
    if not la_ten_dang_nhap_hop_le(gia_tri):
        raise LoiKiemTra(
            "Tên đăng nhập phải dài 4–20 ký tự, chỉ gồm chữ cái, chữ số và dấu gạch dưới "
            "(VD: hr_minh)."
        )
    return gia_tri.lower()


def kiem_tra_bat_buoc(gia_tri: str, truong: str) -> str:
    gia_tri = (gia_tri or "").strip()
    if not gia_tri:
        raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
    return gia_tri


# --------------------------------------------------------------------------
# Chuyển đổi số
# --------------------------------------------------------------------------


def doc_so_nguyen(
    gia_tri,
    truong: str,
    toi_thieu_gia_tri: int | None = None,
    toi_da_gia_tri: int | None = None,
) -> int:
    text = str(gia_tri or "").strip()
    if text == "":
        raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
    try:
        so = int(float(text.replace(".", "").replace(",", ".")))
    except (TypeError, ValueError):
        raise LoiKiemTra(f"{truong} phải là số nguyên (bạn nhập: {text}).") from None
    if toi_thieu_gia_tri is not None and so < toi_thieu_gia_tri:
        raise LoiKiemTra(f"{truong} phải lớn hơn hoặc bằng {toi_thieu_gia_tri}.")
    if toi_da_gia_tri is not None and so > toi_da_gia_tri:
        raise LoiKiemTra(f"{truong} phải nhỏ hơn hoặc bằng {toi_da_gia_tri}.")
    return so


def doc_so_thap(
    gia_tri,
    truong: str,
    toi_thieu_gia_tri: float | None = None,
    toi_da_gia_tri: float | None = None,
) -> float:
    text = str(gia_tri or "").strip().replace(",", ".")
    if text == "":
        raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
    try:
        so = float(text)
    except (TypeError, ValueError):
        raise LoiKiemTra(f"{truong} phải là số (bạn nhập: {text}).") from None
    if toi_thieu_gia_tri is not None and so < toi_thieu_gia_tri:
        raise LoiKiemTra(f"{truong} phải lớn hơn hoặc bằng {toi_thieu_gia_tri:g}.")
    if toi_da_gia_tri is not None and so > toi_da_gia_tri:
        raise LoiKiemTra(f"{truong} phải nhỏ hơn hoặc bằng {toi_da_gia_tri:g}.")
    return so


def doc_tien(gia_tri, truong: str = "Mức lương") -> int:
    """Chấp nhận "12000000", "12.000.000", "12,000,000 đ"."""
    if isinstance(gia_tri, (int, float)):
        so = int(gia_tri)
    else:
        text = str(gia_tri or "").strip()
        if not text:
            raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
        digits = re.sub(r"[^\d]", "", text)
        if not digits:
            raise LoiKiemTra(f"{truong} phải là số (bạn nhập: {text}).")
        so = int(digits)
    if so < 0:
        raise LoiKiemTra(f"{truong} không được âm.")
    return so


# --------------------------------------------------------------------------
# Ngày / giờ
# --------------------------------------------------------------------------


def ngay_sang_chuoi(gia_tri: date | None) -> str:
    if not gia_tri:
        return ""
    return gia_tri.strftime(DATE_FORMAT_DISPLAY)


def thoi_gian_sang_chuoi(gia_tri: datetime | None) -> str:
    if not gia_tri:
        return ""
    return gia_tri.strftime("%d/%m/%Y %H:%M")


def doc_ngay(gia_tri, truong: str = "Ngày", bat_buoc: bool = False) -> date | None:
    """Chuyển ``dd/mm/yyyy``, ``yyyy-mm-dd`` hoặc ``date`` sang ``date``."""
    if isinstance(gia_tri, datetime):
        return gia_tri.date()
    if isinstance(gia_tri, date):
        return gia_tri

    text = str(gia_tri or "").strip()
    if not text:
        if bat_buoc:
            raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
        return None

    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise LoiKiemTra(
        f"{truong} không hợp lệ. Vui lòng nhập theo dạng dd/mm/yyyy "
        "(VD: 20/05/2000) và là ngày có thật."
    )


def doc_ngay_hoac_none(gia_tri) -> date | None:
    """Dùng khi đọc JSON: dữ liệu hỏng thì trả ``None`` thay vì làm sập ứng dụng."""
    try:
        return doc_ngay(gia_tri)
    except LoiKiemTra:
        return None


def doc_thoi_gian(gia_tri, truong: str = "Thời gian", bat_buoc: bool = False) -> datetime | None:
    if isinstance(gia_tri, datetime):
        return gia_tri
    if isinstance(gia_tri, date):
        return datetime(gia_tri.year, gia_tri.month, gia_tri.day)

    text = str(gia_tri or "").strip()
    if not text:
        if bat_buoc:
            raise LoiKiemTra(f"Vui lòng nhập {truong.lower()}.")
        return None

    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%d/%m/%Y %H:%M:%S"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    raise LoiKiemTra(
        f"{truong} không hợp lệ. Vui lòng nhập theo dạng dd/mm/yyyy HH:MM."
    )


def doc_thoi_gian_hoac_none(gia_tri) -> datetime | None:
    try:
        return doc_thoi_gian(gia_tri)
    except LoiKiemTra:
        return None


def doc_gio(gio, mot_phut, truong: str = "Giờ phỏng vấn") -> tuple[int, int]:
    gio = doc_so_nguyen(gio, "Giờ", 0, 23)
    mot_phut = doc_so_nguyen(mot_phut, "Phút", 0, 59)
    return gio, mot_phut


def combine(ngay_gia_tri: date, gio: int, mot_phut: int) -> datetime:
    return datetime(ngay_gia_tri.year, ngay_gia_tri.month, ngay_gia_tri.day, gio, mot_phut)


def today() -> date:
    return date.today()


def so_ngay_giua(bat_dau: date, ket_thuc: date) -> int:
    return (ket_thuc - bat_dau).days


def cong_phut(moment: datetime, phut: int) -> datetime:
    return moment + timedelta(minutes=phut)


# --------------------------------------------------------------------------
# Tuổi & định dạng hiển thị
# --------------------------------------------------------------------------


def tinh_tuoi(ngay_sinh: date | None, on_ngay: date | None = None) -> int | None:
    if not ngay_sinh:
        return None
    reference = on_ngay or date.today()
    return reference.year - ngay_sinh.year - (
        (reference.month, reference.day) < (ngay_sinh.month, ngay_sinh.day)
    )


def kiem_tra_tuoi(ngay_sinh: date | None, truong: str = "Ngày sinh") -> None:
    if not ngay_sinh:
        return
    tuoi = tinh_tuoi(ngay_sinh)
    if tuoi is None or tuoi < MIN_AGE or tuoi > MAX_AGE:
        raise LoiKiemTra(
            f"{truong} không hợp lệ: tuổi ứng viên phải trong khoảng "
            f"{MIN_AGE}–{MAX_AGE} (hiện tại: {tuoi})."
        )


def dinh_dang_tien(so_luong_tien) -> str:
    try:
        return f"{int(so_luong_tien):,}".replace(",", ".") + " đ"
    except (TypeError, ValueError):
        return "0 đ"


def dinh_dang_phan_tram(gia_tri: float | None, digits: int = 1) -> str:
    if gia_tri is None:
        return "—"
    return f"{gia_tri:.{digits}f}%"


def dinh_dang_diem(gia_tri: float | None) -> str:
    if gia_tri is None:
        return "—"
    return f"{gia_tri:g}/10"
