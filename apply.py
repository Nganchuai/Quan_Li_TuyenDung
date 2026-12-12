"""Cổng ứng tuyển dành cho **người ứng tuyển** – chạy độc lập, không cần đăng nhập.

Chạy::

    python apply.py
    python apply.py --data-dir "D:/du_lieu_tuyen_dung"

Ứng viên chọn vị trí đang tuyển, điền đầy đủ thông tin liên hệ rồi gửi hồ sơ.
Hồ sơ được ghi vào cùng bộ dữ liệu JSON và xuất hiện ở giai đoạn “Ứng tuyển”
trong tab Pipeline của nhân viên tuyển dụng.
"""

from __future__ import annotations

import sys
import tkinter as tk

import cau_hinh
from ngu_canh import NguCanhUngDung
from ui.cua_so_ung_tuyen import CuaSoUngTuyen
from ui.chu_de import cau_hinh_kieu
from utils.ngoai_le import LoiTuyenDung, LoiLuuTru

USAGE = f"""\
{cau_hinh.TIEU_DE_UNG_DUNG} – Cổng ứng tuyển (dành cho người ứng tuyển)

Cách dùng:
  python apply.py [tùy chọn]

Tùy chọn:
  --data-dir <thư mục>   Dùng thư mục dữ liệu khác (mặc định: ./data)
  -h, --help             In hướng dẫn này rồi thoát
"""


def in_an_toan(thong_bao: str = "") -> None:
    """In ra console nếu có (bỏ qua khi console không hỗ trợ Unicode)."""
    if sys.stdout is None:
        return
    try:
        print(thong_bao)
    except (OSError, ValueError):
        pass


def doc_tham_so(argv: list[str]) -> str:
    thu_muc_du_lieu = ""
    index = 0
    while index < len(argv):
        tham_so = argv[index]
        if tham_so in ("-h", "--help"):
            in_an_toan(USAGE)
            raise SystemExit(0)
        if tham_so == "--data-dir":
            index += 1
            if index >= len(argv):
                raise SystemExit("Lỗi: --data-dir cần một đường dẫn thư mục.")
            thu_muc_du_lieu = argv[index]
        elif tham_so.startswith("--data-dir="):
            thu_muc_du_lieu = tham_so.split("=", 1)[1]
        else:
            raise SystemExit(f"Lỗi: tham số không hợp lệ “{tham_so}”.\n\n{USAGE}")
        index += 1
    return thu_muc_du_lieu


def main(argv: list[str] | None = None) -> int:
    cac_tham_so = list(sys.argv[1:] if argv is None else argv)
    try:
        thu_muc_du_lieu = doc_tham_so(cac_tham_so)
    except SystemExit as exc:
        if exc.code not in (0, None):
            in_an_toan(str(exc.code))
        return int(exc.code or 0)

    if thu_muc_du_lieu:
        cau_hinh.ap_dung_thu_muc_du_lieu(thu_muc_du_lieu)

    try:
        ngu_can = NguCanhUngDung()
    except LoiLuuTru as exc:
        in_an_toan(f"Không đọc được dữ liệu: {exc}")
        return 1

    root = tk.Tk()
    root.withdraw()
    root.title(cau_hinh.TIEU_DE_UNG_DUNG)
    cau_hinh_kieu(root)

    cua_so = CuaSoUngTuyen(root, ngu_can)
    # Cửa sổ gốc đang ẩn nên Toplevel bị Tk giữ ở trạng thái withdrawn.
    root.update()
    cua_so.deiconify()
    cua_so.lift()
    cua_so.focus_force()

    try:
        root.wait_window(cua_so)
    except tk.TclError:  # pragma: no cover - cửa sổ bị đóng đột ngột
        pass
    finally:
        try:
            root.destroy()
        except tk.TclError:
            pass

    in_an_toan("Cảm ơn bạn đã quan tâm và nộp hồ sơ ứng tuyển.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except LoiTuyenDung as error:  # pragma: no cover - phòng hờ lỗi nghiệp vụ
        in_an_toan(f"Lỗi: {error}")
        sys.exit(1)
