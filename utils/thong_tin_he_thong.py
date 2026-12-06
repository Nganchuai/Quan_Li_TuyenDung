"""Tiện ích hệ thống – minh họa việc sử dụng module ``sys`` (mục 7.8)."""

from __future__ import annotations

import os
import platform
import sys

import cau_hinh


def da_dong_bang() -> bool:
    """True nếu đang chạy từ file .exe do PyInstaller đóng gói."""
    return bool(getattr(sys, "frozen", False))


def doc_tham_so_dong_lenh(argv: list[str] | None = None) -> dict:
    """Phân tích tham số dòng lệnh bằng ``sys.argv``.

    Hỗ trợ::

        python main.py --data-dir D:\\data
        python main.py --reset-sample
    """
    argv = list(sys.argv[1:] if argv is None else argv)
    cac_tuy_chon: dict = {"data_dir": None, "reset_sample": False, "help": False}

    index = 0
    while index < len(argv):
        arg = argv[index]
        if arg in ("-h", "--help"):
            cac_tuy_chon["help"] = True
            index += 1
        elif arg == "--reset-sample":
            cac_tuy_chon["reset_sample"] = True
            index += 1
        elif arg == "--data-dir":
            if index + 1 >= len(argv):
                raise SystemExit("Thiếu giá trị cho tham số --data-dir.")
            cac_tuy_chon["data_dir"] = argv[index + 1]
            index += 2
        elif arg.startswith("--data-dir="):
            cac_tuy_chon["data_dir"] = arg.split("=", 1)[1]
            index += 1
        else:
            raise SystemExit(f"Tham số không hợp lệ: {arg}. Dùng --help để xem hướng dẫn.")
    return cac_tuy_chon


def he_thong_thong_tin() -> dict:
    """Thông tin môi trường hiển thị trong hộp thoại *Giới thiệu / Thông tin hệ thống*."""
    info = {
        "python_version": sys.version.split()[0],
        "python_build": platform.python_build(),
        "implementation": platform.python_implementation(),
        "platform": sys.platform,
        "os": platform.platform(),
        "machine": platform.machine(),
        "executable": sys.executable,
        "frozen": da_dong_bang(),
        "base_dir": cau_hinh.THU_MUC_GOC,
        "data_dir": cau_hinh.THU_MUC_DU_LIEU,
        "argv": list(sys.argv),
    }
    try:
        import tkinter as tk

        info["tk_version"] = tk.TkVersion
    except Exception:  # pragma: no cover - chỉ để hiển thị thông tin
        info["tk_version"] = "không khả dụng"
    return info


def dinh_dang_thong_tin_he_thong() -> str:
    info = he_thong_thong_tin()
    cac_dong_van_ban = [
        f"Python: {info['python_version']} ({info['implementation']})",
        f"Hệ điều hành: {info['os']}",
        f"Nền tảng: {info['platform']} / {info['machine']}",
        f"Tkinter: {info['tk_version']}",
        f"Thư mục dữ liệu: {info['data_dir']}",
        f"Chạy từ .exe: {'Có' if info['frozen'] else 'Không'}",
        f"Tham số: {' '.join(info['argv']) or '(không có)'}",
    ]
    return os.linesep.join(cac_dong_van_ban)


def thoat_with_loi(thong_bao: str, ma: int = 1) -> None:
    """Ghi lỗi khởi động nghiêm trọng ra stderr rồi thoát bằng ``sys.exit``."""
    print(f"[LỖI KHỞI ĐỘNG] {thong_bao}", file=sys.stderr)
    sys.exit(ma)
