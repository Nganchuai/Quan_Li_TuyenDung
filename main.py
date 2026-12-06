"""Điểm chạy thử **Hệ thống Quản lý Tuyển dụng** –

Giai đoạn này mới xong phần lõi (models, managers, services, storage, utils),
nên ``main.py`` chạy trên console: mô phỏng một quy trình tuyển dụng rồi chạy kiểm thử.

Chạy::

    python main.py           # chạy demo + kiểm thử
    python main.py --demo    # chỉ chạy demo
    python main.py --test    # chỉ chạy kiểm thử
"""

from __future__ import annotations

import logging
import shutil
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta

from hang_so import STAGES, RESULT_PASS
from models import ViTri, UngVien
from ngu_canh import NguCanhUngDung
from utils.ngoai_le import LoiTuyenDung


def demo() -> None:
    """Chạy thử từng chức năng trên dữ liệu tạm và in kết quả ra console."""
    thu_muc = tempfile.mkdtemp(prefix="tuyen_dung_demo_")
    logging.disable(logging.CRITICAL)  # ẩn log để dễ đọc kết quả demo
    try:
        app = NguCanhUngDung(thu_muc)
        print("== 1. Đăng nhập quản trị (tài khoản tạo ở lần chạy đầu)")
        ten, mat_khau = app.thong_tin_chay_dau
        nguoi_dung = app.xac_thuc.dang_nhap(ten, mat_khau)
        print(f"   Đăng nhập: {nguoi_dung.ten_dang_nhap} ({nguoi_dung.nhan_vai_tro})")

        print("== 2. Thêm vị trí tuyển dụng")
        vi_tri = app.cac_vi_tri.add(ViTri(
            title="Lập trình viên Python", phong_ban="Kỹ thuật", so_luong=2,
            requirements=["Python", "SQL"], luong_toi_thieu=10_000_000,
            luong_toi_da=20_000_000, han_chot=date.today() + timedelta(days=30),
        ))
        print(f"   {vi_tri.id} – {vi_tri.title} – {vi_tri.trang_thai}")

        print("== 3. Thêm ứng viên và tạo hồ sơ ứng tuyển")
        ung_vien = app.cac_ung_vien.add(UngVien(
            ho_ten="Nguyễn Văn An", email="an.nguyen@gmail.com", dien_thoai="0912345678",
            ngay_sinh=date(2000, 5, 1), nguon="Website", cac_ky_nang=["Python"],
        ))
        ho_so = app.cac_ho_so.tao_ho_so(ung_vien.id, vi_tri.id)
        print(f"   {ung_vien.id} – {ung_vien.ho_ten} → hồ sơ {ho_so.id} ({ho_so.giai_doan})")

        print("== 4. Chuyển vòng, đặt lịch và đánh giá phỏng vấn")
        app.cac_ho_so.tien(ho_so.id)
        pv = app.cac_phong_van.lich(ho_so.id, STAGES[1], datetime.now() + timedelta(days=2),
                                    "Trần Thị Bình", link_hop="https://meet.google.com/abc-defg-hij")
        app.cac_phong_van.luu_danh_gia(pv.id, 8.5, "Nền tảng tốt", RESULT_PASS)
        print(f"   Phỏng vấn {pv.id}: 8.5/10 – {RESULT_PASS}")
        print(app.cac_ho_so.van_ban_lich_su(app.cac_ho_so.get(ho_so.id)))

        print("== 5. Sinh dữ liệu mẫu và thống kê")
        print(f"   Đã sinh: {app.sample.tao(so_ung_vien=30, seed=1)}")
        tk = app.thong_ke.tom_tat()
        print(f"   Tổng hồ sơ: {tk['total_applications']} | Đã tuyển: {tk['hired']} | "
              f"Bị loại: {tk['rejected']} | Tỉ lệ tuyển: {tk['hire_rate']:.1f}%")

        print("== 6. Xuất báo cáo và sao lưu")
        for duong_dan in app.cac_bao_cao.xuat_tat_ca():
            print(f"   Xuất: {duong_dan}")
        print(f"   Sao lưu: {app.sao_luu.tao_ban_sao_luu('demo')}")
    except LoiTuyenDung as exc:
        print(f"   LỖI NGHIỆP VỤ: {exc}")
    finally:
        logging.disable(logging.NOTSET)
        shutil.rmtree(thu_muc, ignore_errors=True)


def chay_kiem_thu() -> bool:
    import kiem_thu
    ket_qua = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromModule(kiem_thu))
    return ket_qua.wasSuccessful()


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252
    sys.stderr.reconfigure(encoding="utf-8")
    tham_so = sys.argv[1:] if argv is None else argv
    if "--test" not in tham_so:
        demo()
    if "--demo" not in tham_so:
        print("\n== KIỂM THỬ ==")
        return 0 if chay_kiem_thu() else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
