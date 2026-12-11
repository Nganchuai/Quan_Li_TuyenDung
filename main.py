"""Điểm khởi động ứng dụng **Hệ thống Quản lý Tuyển dụng**.

Chạy::

    python main.py
    python main.py --data-dir "D:/du_lieu_tuyen_dung"
    python main.py --reset-sample

Ứng dụng dùng ``sys.argv`` để nhận tham số dòng lệnh, sau đó mở vòng lặp
đăng nhập → cửa sổ chính → (đăng xuất) → đăng nhập lại.
"""

from __future__ import annotations

import sys
import tkinter as tk

import customtkinter as ctk

import cau_hinh
from ngu_canh import NguCanhUngDung
from ui.cua_so_dang_nhap import CuaSoDangNhap
from ui.cua_so_chinh import CuaSoChinh
from utils.ngoai_le import LoiTuyenDung, LoiLuuTru
from utils.nhat_ky import lay_logger, ghi_nhat_ky

USAGE = f"""\
{cau_hinh.TIEU_DE_UNG_DUNG} – phiên bản {cau_hinh.PHIEN_BAN_UNG_DUNG}

Cách dùng:
  python main.py [tùy chọn]

Tùy chọn:
  --data-dir <thư mục>   Dùng thư mục dữ liệu khác (mặc định: ./data)
  --reset-sample         Sinh lại dữ liệu mẫu sau khi đăng nhập bằng quản trị
  --version              In phiên bản rồi thoát
  -h, --help             In hướng dẫn này rồi thoát
"""


def in_an_toan(thong_bao: str = "") -> None:
    """In ra console nếu có (bản đóng gói ``pythonw`` không có stdout)."""
    if sys.stdout is not None:
        try:
            print(thong_bao)
        except (OSError, ValueError):  # pragma: no cover - console đã đóng
            pass


def doc_tham_so(argv: list[str]) -> tuple[str, bool]:
    """Đọc tham số dòng lệnh; trả về ``(data_dir, reset_sample)``."""
    thu_muc_du_lieu = ""
    dat_lai_mau = False
    index = 0
    while index < len(argv):
        tham_so = argv[index]
        if tham_so in ("-h", "--help"):
            in_an_toan(USAGE)
            raise SystemExit(0)
        if tham_so == "--version":
            in_an_toan(f"{cau_hinh.TIEU_DE_UNG_DUNG} {cau_hinh.PHIEN_BAN_UNG_DUNG}")
            raise SystemExit(0)
        if tham_so == "--reset-sample":
            dat_lai_mau = True
        elif tham_so == "--data-dir":
            index += 1
            if index >= len(argv):
                raise SystemExit("Lỗi: --data-dir cần một đường dẫn thư mục.")
            thu_muc_du_lieu = argv[index]
        elif tham_so.startswith("--data-dir="):
            thu_muc_du_lieu = tham_so.split("=", 1)[1]
        else:
            raise SystemExit(f"Lỗi: tham số không hợp lệ “{tham_so}”.\n\n{USAGE}")
        index += 1
    return thu_muc_du_lieu, dat_lai_mau


# ----------------------------------------------------------------------
def hien_loi_nghiem_trong(thong_bao: str) -> None:
    """Hiển thị lỗi khởi động bằng hộp thoại (nếu tạo được cửa sổ Tk)."""
    in_an_toan(thong_bao)
    try:
        root = tk.Tk()
        root.withdraw()
        from tkinter import messagebox

        messagebox.showerror("Không khởi động được", thong_bao, parent=root)
        root.destroy()
    except tk.TclError:  # pragma: no cover - môi trường không có màn hình
        pass


def mo_dang_nhap(ngu_can: NguCanhUngDung) -> bool:
    """Mở cửa sổ đăng nhập; trả về ``True`` nếu đăng nhập thành công."""
    dang_nhap = CuaSoDangNhap(ngu_can)
    dang_nhap.mainloop()
    return dang_nhap.ket_qua_nguoi_dung is not None


def chay_ung_dung(ngu_can: NguCanhUngDung, dat_lai_mau: bool = False) -> int:
    """Vòng lặp đăng nhập – cửa sổ chính – đăng xuất."""
    nhat_ky = lay_logger("main")
    dau_tien_vong = True

    while True:
        if not mo_dang_nhap(ngu_can):
            nhat_ky.info("Người dùng đóng cửa sổ đăng nhập, thoát ứng dụng")
            return 0

        if ngu_can.thong_tin_chay_dau:
            in_an_toan(
                "Tài khoản quản trị đã được tạo. Mật khẩu tạm thời nằm trong: "
                f"{cau_hinh.TEP_MAT_KHAU_QUAN_TRI}"
            )
            ngu_can.thong_tin_chay_dau = None

        if dau_tien_vong and dat_lai_mau:
            dau_tien_vong = False
            if ngu_can.co_quyen("sample.generate"):
                try:
                    tom_tat = ngu_can.sample.tao(so_ung_vien=60, dat_lai=True)
                    nhat_ky.info(
                        "Sinh lại dữ liệu mẫu: %s vị trí, %s ứng viên, %s hồ sơ",
                        tom_tat["positions"], tom_tat["candidates"], tom_tat["applications"],
                    )
                except LoiTuyenDung as exc:
                    nhat_ky.warning("Không sinh được dữ liệu mẫu: %s", exc)
            else:
                nhat_ky.warning("--reset-sample cần đăng nhập bằng tài khoản quản trị")

        ung_dung = CuaSoChinh(ngu_can)
        ung_dung.mainloop()

        if not ung_dung.dang_xuat_requested:
            nhat_ky.info("Ứng dụng đã đóng")
            return 0
        ghi_nhat_ky("system", "PHIÊN MỚI", "Người dùng đăng xuất, quay lại màn hình đăng nhập")


# ----------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    cac_tham_so = list(sys.argv[1:] if argv is None else argv)
    try:
        thu_muc_du_lieu, dat_lai_mau = doc_tham_so(cac_tham_so)
    except SystemExit as exc:
        if exc.code not in (0, None):
            in_an_toan(str(exc.code))
        return int(exc.code or 0)

    if thu_muc_du_lieu:
        cau_hinh.ap_dung_thu_muc_du_lieu(thu_muc_du_lieu)

    # Giữ tỉ lệ pixel 1:1 để các widget ttk/Canvas cũ không bị lệch so với widget CTk.
    ctk.deactivate_automatic_dpi_awareness()
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    try:
        ngu_can = NguCanhUngDung()
    except LoiLuuTru as exc:
        hien_loi_nghiem_trong(
            f"Không đọc được dữ liệu:\n{exc}\n\n"
            "Hãy kiểm tra thư mục data/ hoặc khôi phục từ thư mục data/backup/."
        )
        return 1
    except Exception as exc:  # noqa: BLE001 - báo lỗi thân thiện khi khởi động
        hien_loi_nghiem_trong(f"Lỗi khởi động ứng dụng:\n{exc}")
        return 1

    in_an_toan(f"{cau_hinh.TIEU_DE_UNG_DUNG} {cau_hinh.PHIEN_BAN_UNG_DUNG}")
    in_an_toan(f"Thư mục dữ liệu: {cau_hinh.THU_MUC_DU_LIEU}")
    if ngu_can.thong_tin_chay_dau:
        ten_dang_nhap, _mat_khau = ngu_can.thong_tin_chay_dau
        in_an_toan(
            f"Đã tạo tài khoản quản trị “{ten_dang_nhap}”. "
            f"Mật khẩu tạm thời: xem {cau_hinh.TEP_MAT_KHAU_QUAN_TRI}"
        )

    try:
        return chay_ung_dung(ngu_can, dat_lai_mau)
    except KeyboardInterrupt:
        in_an_toan("\nĐã dừng theo yêu cầu.")
        return 0
    except tk.TclError as exc:
        hien_loi_nghiem_trong(f"Lỗi giao diện đồ họa:\n{exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
