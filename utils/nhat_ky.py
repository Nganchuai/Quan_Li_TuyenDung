"""Ghi nhật ký hoạt động ra ``data/logs/activity.log``."""

from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler

import cau_hinh

_configured = False


def setup_logging() -> None:
    """Cấu hình logging một lần duy nhất cho toàn ứng dụng."""
    global _configured
    if _configured:
        return

    os.makedirs(os.path.dirname(cau_hinh.TEP_NHAT_KY), exist_ok=True)
    bo_dinh_dang = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)-12s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    root = logging.getLogger()
    root.setLevel(logging.INFO)

    tep_xu_ly = RotatingFileHandler(
        cau_hinh.TEP_NHAT_KY, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    tep_xu_ly.setFormatter(bo_dinh_dang)
    root.addHandler(tep_xu_ly)

    console = logging.StreamHandler()
    console.setFormatter(bo_dinh_dang)
    root.addHandler(console)

    _configured = True


def lay_logger(name: str) -> logging.Logger:
    setup_logging()
    return logging.getLogger(name)


def ghi_nhat_ky(nguoi_dung: str, action: str, chi_tiet: str = "") -> None:
    """Ghi một dòng nhật ký hoạt động của người dùng."""
    nhat_ky = lay_logger("activity")
    if chi_tiet:
        nhat_ky.info("%s | %s | %s", nguoi_dung or "system", action, chi_tiet)
    else:
        nhat_ky.info("%s | %s", nguoi_dung or "system", action)


def doc_cuoi(cac_dong_van_ban: int = 100) -> str:
    """Đọc ``lines`` dòng cuối của file nhật ký (dùng cho tab Quản trị)."""
    try:
        with open(cau_hinh.TEP_NHAT_KY, "r", encoding="utf-8") as handle:
            noi_dung = handle.readlines()
    except FileNotFoundError:
        return "(Chưa có nhật ký hoạt động)"
    except OSError as exc:
        return f"(Không đọc được nhật ký: {exc})"
    return "".join(noi_dung[-cac_dong_van_ban:]).strip() or "(Chưa có nhật ký hoạt động)"
