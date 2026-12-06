"""Băm và kiểm tra mật khẩu bằng PBKDF2-HMAC-SHA256 (không lưu mật khẩu thô)."""

from __future__ import annotations

import hashlib
import hmac
import os
import re

from hang_so import PASSWORD_PATTERN
from utils.ngoai_le import LoiKiemTra

ITERATIONS = 100_000
SO_BYTE_MUOI = 16


def ma_hoa_mat_khau(mat_khau: str, muoi: bytes | None = None) -> tuple[str, str]:
    """Trả về ``(salt_hex, hash_hex)``. Nếu không truyền ``salt`` sẽ sinh salt mới."""
    if mat_khau is None:
        mat_khau = ""
    muoi = muoi or os.urandom(SO_BYTE_MUOI)
    ban_tom_tat = hashlib.pbkdf2_hmac("sha256", mat_khau.encode("utf-8"), muoi, ITERATIONS)
    return muoi.hex(), ban_tom_tat.hex()


def xac_minh_mat_khau(mat_khau: str, chuoi_muoi: str, chuoi_ma_hoa: str) -> bool:
    """So sánh mật khẩu người dùng nhập với hash đã lưu (so sánh hằng thời gian)."""
    try:
        muoi = bytes.fromhex(chuoi_muoi or "")
    except ValueError:
        return False
    if not muoi or not chuoi_ma_hoa:
        return False
    _, new_ma_hoa = ma_hoa_mat_khau(mat_khau or "", muoi)
    return hmac.compare_digest(new_ma_hoa, chuoi_ma_hoa)


def kiem_tra_do_manh_mat_khau(mat_khau: str) -> None:
    """Mật khẩu tối thiểu 8 ký tự, có ít nhất 1 chữ cái và 1 chữ số."""
    if not mat_khau:
        raise LoiKiemTra("Vui lòng nhập mật khẩu.")
    if not re.match(PASSWORD_PATTERN, mat_khau):
        raise LoiKiemTra(
            "Mật khẩu phải có tối thiểu 8 ký tự, gồm cả chữ cái và chữ số "
            "(ví dụ: Hr12345678)."
        )


def tao_mat_khau(length: int = 12) -> str:
    """Sinh mật khẩu ngẫu nhiên đủ mạnh (dùng cho tài khoản admin lần chạy đầu)."""
    from string import ascii_letters, digits

    alphabet = ascii_letters + digits
    while True:
        ung_vien = "".join(alphabet[os.urandom(1)[0] % len(alphabet)] for _ in range(length))
        if re.match(PASSWORD_PATTERN, ung_vien):
            return ung_vien
