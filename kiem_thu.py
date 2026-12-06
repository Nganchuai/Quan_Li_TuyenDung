"""KIỂM THỬ – HỆ THỐNG QUẢN LÝ TUYỂN DỤNG 

Ở giai đoạn này đã hoàn thành phần lõi (không có UI):
  - models   : ViTri, UngVien, HoSoUngTuyen, PhongVan, DanhGia, NguoiDung
  - managers : xác thực/phân quyền, vị trí, ứng viên, hồ sơ (pipeline), phỏng vấn, thống kê
  - services : cổng ứng tuyển, báo cáo CSV/JSON/TXT, sinh dữ liệu mẫu
  - storage  : lưu JSON, sao lưu / khôi phục
  - utils    : kiểm tra dữ liệu, băm mật khẩu PBKDF2, ngoại lệ riêng



Chạy:  python kiem_thu.py   (hoặc python main.py --test)
"""

from __future__ import annotations

import logging
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hang_so import STAGES, RESULT_PASS, RESULT_FAIL  # noqa: E402
from models import ViTri, UngVien  # noqa: E402
from ngu_canh import NguCanhUngDung  # noqa: E402
from utils.bao_mat import ma_hoa_mat_khau, xac_minh_mat_khau, kiem_tra_do_manh_mat_khau  # noqa: E402
from utils.kiem_tra_du_lieu import (  # noqa: E402
    la_email_hop_le, la_dien_thoai_hop_le, la_ho_ten_hop_le, tinh_tuoi, bo_dau,
)
from utils.ngoai_le import LoiKiemTra, LoiTrungLap, LoiNghiepVu, TuChoiQuyen  # noqa: E402

# Tắt log của ứng dụng khi kiểm thử: chỉ hiện kết quả từng test cho gọn.
logging.disable(logging.CRITICAL)


class CoSoKiemThu(unittest.TestCase):
    """Mỗi test chạy trên một thư mục dữ liệu tạm, không đụng tới dữ liệu thật."""

    def setUp(self):
        self.thu_muc = tempfile.mkdtemp(prefix="tuyen_dung_test_")
        self.app = NguCanhUngDung(self.thu_muc)
        ten, mat_khau = self.app.thong_tin_chay_dau  # admin tạo ở lần chạy đầu
        self.app.xac_thuc.dang_nhap(ten, mat_khau)

    def tearDown(self):
        shutil.rmtree(self.thu_muc, ignore_errors=True)

    # --- dữ liệu dùng chung -------------------------------------------------
    def tao_vi_tri(self, title="Lập trình viên Python"):
        return self.app.cac_vi_tri.add(ViTri(
            title=title, phong_ban="Kỹ thuật", so_luong=2,
            requirements=["Python", "SQL"], luong_toi_thieu=10_000_000,
            luong_toi_da=20_000_000, han_chot=date.today() + timedelta(days=30),
        ))

    def tao_ung_vien(self, email="an.nguyen@gmail.com", dien_thoai="0912345678"):
        return self.app.cac_ung_vien.add(UngVien(
            ho_ten="Nguyễn Văn An", email=email, dien_thoai=dien_thoai,
            ngay_sinh=date(2000, 5, 1), nguon="Website", cac_ky_nang=["Python"],
        ))


# ---------------------------------------------------------------------------
# 1. Tiện ích: kiểm tra dữ liệu, bảo mật
# ---------------------------------------------------------------------------
class KiemThuTienIch(unittest.TestCase):
    def test_email(self):
        self.assertTrue(la_email_hop_le("an.nguyen@gmail.com"))
        self.assertFalse(la_email_hop_le("an.nguyen@"))

    def test_so_dien_thoai(self):
        self.assertTrue(la_dien_thoai_hop_le("0912345678"))
        self.assertFalse(la_dien_thoai_hop_le("12345"))

    def test_ho_ten(self):
        self.assertTrue(la_ho_ten_hop_le("Nguyễn Văn An"))
        self.assertFalse(la_ho_ten_hop_le("An123"))

    def test_tinh_tuoi_va_bo_dau(self):
        self.assertEqual(tinh_tuoi(date(2000, 1, 1), date(2026, 1, 1)), 26)
        self.assertEqual(bo_dau("Nguyễn Văn An"), "Nguyen Van An")

    def test_bam_mat_khau(self):
        muoi, ma_hoa = ma_hoa_mat_khau("Hr12345678")
        self.assertNotEqual(ma_hoa, "Hr12345678")  # không lưu mật khẩu thô
        self.assertTrue(xac_minh_mat_khau("Hr12345678", muoi, ma_hoa))
        self.assertFalse(xac_minh_mat_khau("sai_mat_khau1", muoi, ma_hoa))

    def test_mat_khau_yeu(self):
        with self.assertRaises(LoiKiemTra):
            kiem_tra_do_manh_mat_khau("abc")


# ---------------------------------------------------------------------------
# 2. Xác thực & phân quyền
# ---------------------------------------------------------------------------
class KiemThuXacThuc(CoSoKiemThu):
    def test_dang_ky_va_dang_nhap(self):
        self.app.xac_thuc.register("hr01", "Trần Thị Bình", "Hr12345678", "Hr12345678")
        nguoi_dung = self.app.xac_thuc.dang_nhap("hr01", "Hr12345678")
        self.assertEqual(nguoi_dung.vai_tro, "recruiter")

    def test_dang_ky_trung_ten(self):
        self.app.xac_thuc.register("hr01", "Trần Thị Bình", "Hr12345678", "Hr12345678")
        with self.assertRaises(LoiTrungLap):
            self.app.xac_thuc.register("hr01", "Lê Văn Cường", "Hr12345678", "Hr12345678")

    def test_sai_mat_khau(self):
        with self.assertRaises(TuChoiQuyen):
            self.app.xac_thuc.dang_nhap("admin", "SaiMatKhau1")

    def test_chua_dang_nhap_bi_tu_choi(self):
        self.app.xac_thuc.dang_xuat()
        with self.assertRaises(TuChoiQuyen):
            self.tao_vi_tri()


# ---------------------------------------------------------------------------
# 3. Vị trí & ứng viên (CRUD + lưu JSON)
# ---------------------------------------------------------------------------
class KiemThuViTriUngVien(CoSoKiemThu):
    def test_them_vi_tri(self):
        vi_tri = self.tao_vi_tri()
        self.assertTrue(vi_tri.dang_mo())
        self.assertIn(vi_tri, self.app.cac_vi_tri.mo_vi_tri())

    def test_them_ung_vien_va_tim_theo_email(self):
        ung_vien = self.tao_ung_vien()
        self.assertEqual(self.app.cac_ung_vien.tim_theo_email("an.nguyen@gmail.com"), [ung_vien])

    def test_ung_vien_email_sai(self):
        with self.assertRaises(LoiKiemTra):
            UngVien(ho_ten="Nguyễn Văn An", email="khong-hop-le").kiem_tra_hop_le()

    def test_du_lieu_luu_xuong_file(self):
        vi_tri = self.tao_vi_tri()
        self.app.tai_lai_tat_ca()  # đọc lại từ JSON
        self.assertIsNotNone(self.app.cac_vi_tri.tim(vi_tri.id))


# ---------------------------------------------------------------------------
# 4. Hồ sơ ứng tuyển (pipeline) & phỏng vấn
# ---------------------------------------------------------------------------
class KiemThuQuyTrinhTuyenDung(CoSoKiemThu):
    def setUp(self):
        super().setUp()
        self.vi_tri = self.tao_vi_tri()
        self.ung_vien = self.tao_ung_vien()
        self.ho_so = self.app.cac_ho_so.tao_ho_so(self.ung_vien.id, self.vi_tri.id)

    def test_ho_so_bat_dau_o_vong_ung_tuyen(self):
        self.assertEqual(self.ho_so.giai_doan, STAGES[0])

    def test_khong_nop_trung(self):
        with self.assertRaises(LoiTrungLap):
            self.app.cac_ho_so.tao_ho_so(self.ung_vien.id, self.vi_tri.id)

    def test_chuyen_vong_khi_dat(self):
        self.app.cac_ho_so.ghi_ket_qua(self.ho_so.id, RESULT_PASS)  # vòng Ứng tuyển đã Đạt sẵn
        _, vong_moi = self.app.cac_ho_so.tien(self.ho_so.id)
        self.assertEqual(vong_moi, STAGES[1])

    def test_khong_chuyen_vong_khi_chua_co_ket_qua(self):
        self.app.cac_ho_so.tien(self.ho_so.id)  # -> Sàng lọc (kết quả: Chưa có)
        with self.assertRaises(LoiNghiepVu):
            self.app.cac_ho_so.tien(self.ho_so.id)

    def test_khong_dat_thi_bi_loai(self):
        self.app.cac_ho_so.tien(self.ho_so.id)
        ho_so = self.app.cac_ho_so.ghi_ket_qua(self.ho_so.id, RESULT_FAIL, "Thiếu kinh nghiệm")
        self.assertTrue(ho_so.da_ket_thuc)

    def test_dat_lich_va_danh_gia_phong_van(self):
        self.app.cac_ho_so.tien(self.ho_so.id)  # -> Sàng lọc hồ sơ
        luc = datetime.now() + timedelta(days=2)
        pv = self.app.cac_phong_van.lich(self.ho_so.id, STAGES[1], luc, "Trần Thị Bình",
                                         link_hop="https://meet.google.com/abc-defg-hij")
        self.app.cac_phong_van.luu_danh_gia(pv.id, 8.5, "Tốt", RESULT_PASS)
        self.assertEqual(self.app.cac_ho_so.get(self.ho_so.id).ket_qua_hien_tai, RESULT_PASS)

    def test_khong_dat_lich_trong_qua_khu(self):
        with self.assertRaises(LoiNghiepVu):
            self.app.cac_phong_van.lich(self.ho_so.id, STAGES[1],
                                        datetime.now() - timedelta(days=1), "Trần Thị Bình",
                                        link_hop="https://meet.google.com/abc-defg-hij")


# ---------------------------------------------------------------------------
# 5. Dịch vụ: cổng ứng tuyển, thống kê, báo cáo, sao lưu, dữ liệu mẫu
# ---------------------------------------------------------------------------
class KiemThuDichVu(CoSoKiemThu):
    def test_cong_ung_tuyen(self):
        vi_tri = self.tao_vi_tri()
        du_lieu = {"position_id": vi_tri.id, "full_name": "Lê Văn Cường",
                   "email": "cuong.le@gmail.com", "phone": "0987654321",
                   "birth_date": date(1999, 3, 3), "skills": ["Python"]}
        self.assertTrue(self.app.cong.du_dieu_kien(du_lieu), self.app.cong.dieukien(du_lieu))
        ung_vien, ho_so = self.app.cong.nop(du_lieu)
        self.assertEqual(ho_so.ung_vien_id, ung_vien.id)
        self.assertFalse(self.app.cong.du_dieu_kien(du_lieu))  # nộp lại -> trùng

    def test_sinh_du_lieu_mau_va_thong_ke(self):
        tom_tat = self.app.sample.tao(so_ung_vien=20, seed=1)
        self.assertEqual(tom_tat["candidates"], 20)
        tk = self.app.thong_ke.tom_tat()
        self.assertEqual(tk["total_applications"], len(self.app.cac_ho_so.items))
        self.assertEqual(tk["total_candidates"], 20)

    def test_xuat_bao_cao(self):
        self.app.sample.tao(so_ung_vien=10, seed=2)
        for duong_dan in self.app.cac_bao_cao.xuat_tat_ca():
            self.assertTrue(os.path.getsize(duong_dan) > 0, duong_dan)

    def test_sao_luu_va_khoi_phuc(self):
        vi_tri = self.tao_vi_tri()
        ban_sao = self.app.sao_luu.tao_ban_sao_luu("test")
        self.app.cac_vi_tri.delete(vi_tri.id, cascade=True)
        self.app.sao_luu.khoi_phuc(ban_sao)
        self.app.tai_lai_tat_ca()
        self.assertIsNotNone(self.app.cac_vi_tri.tim(vi_tri.id))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252
    sys.stderr.reconfigure(encoding="utf-8")
    print(__doc__)
    unittest.main(verbosity=2)
