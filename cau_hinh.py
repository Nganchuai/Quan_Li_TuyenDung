"""Cấu hình chung của ứng dụng.

Toàn bộ đường dẫn dữ liệu, kích thước cửa sổ, font và màu sắc được tập trung ở đây
để các module khác không phải khai báo lại (yêu cầu "file cấu hình/hằng số").
"""

from __future__ import annotations

import os
import sys


def _compute_co_so_dir() -> str:
    """Thư mục gốc chứa dữ liệu ghi được.

    - Chạy mã nguồn: thư mục chứa ``cau_hinh.py``.
    - Chạy từ file .exe (PyInstaller): thư mục chứa file thực thi, để dữ liệu
      không bị mất khi đóng gói lại.
    """
    if getattr(sys, "frozen", False):  # đang chạy bản đóng gói
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


THU_MUC_GOC: str = _compute_co_so_dir()

THU_MUC_DU_LIEU: str = os.path.join(THU_MUC_GOC, "data")
THU_MUC_SAO_LUU: str = os.path.join(THU_MUC_DU_LIEU, "backup")
THU_MUC_XUAT: str = os.path.join(THU_MUC_DU_LIEU, "exports")
THU_MUC_NHAT_KY: str = os.path.join(THU_MUC_DU_LIEU, "logs")
THU_MUC_CV: str = os.path.join(THU_MUC_DU_LIEU, "cv")  # bản sao CV ứng viên nộp
CV_DUOI_HOP_LE: tuple[str, ...] = (".pdf", ".doc", ".docx")
CV_DUNG_LUONG_TOI_DA_MB: int = 5
TEP_NHAT_KY: str = os.path.join(THU_MUC_NHAT_KY, "activity.log")

TEP_NGUOI_DUNG: str = os.path.join(THU_MUC_DU_LIEU, "users.json")
TEP_VI_TRI: str = os.path.join(THU_MUC_DU_LIEU, "positions.json")
TEP_UNG_VIEN: str = os.path.join(THU_MUC_DU_LIEU, "candidates.json")
TEP_HO_SO: str = os.path.join(THU_MUC_DU_LIEU, "applications.json")
TEP_PHONG_VAN: str = os.path.join(THU_MUC_DU_LIEU, "interviews.json")
TEP_CONG_VIEC_CRAWL: str = os.path.join(THU_MUC_DU_LIEU, "crawled_jobs.json")
TEP_CONG_VIEC_OFFLINE: str = os.path.join(THU_MUC_DU_LIEU, "crawled_jobs_offline.json")
TEP_MAT_KHAU_QUAN_TRI: str = os.path.join(THU_MUC_DU_LIEU, "FIRST_RUN_ADMIN.txt")

# --------------------------------------------------------------------------
# Giao diện
# --------------------------------------------------------------------------
TIEU_DE_UNG_DUNG = "Hệ thống Quản lý Tuyển dụng"
PHIEN_BAN_UNG_DUNG = "1.0.0"
KICH_THUOC_CUA_SO = "1320x760"
KICH_THUOC_TOI_THIEU = (1150, 660)
HO_CHU = "Segoe UI"
CHU_CO_BAN = (HO_CHU, 10)
CHU_DAM = (HO_CHU, 10, "bold")
CHU_NHO = (HO_CHU, 9)
CHU_TIEU_DE = (HO_CHU, 14, "bold")
CHU_TIEU_DE_PHU = (HO_CHU, 11, "bold")
MAU_CHINH = "#1E3A8A"
MAU_CHINH_NHAT = "#2563EB"
MAU_NEN = "#F1F5F9"
MAU_THE = "#FFFFFF"
MAU_THANH_CONG = "#1E8449"
MAU_NGUY_HIEM = "#C0392B"
MAU_CANH_BAO = "#B9770E"
MAU_NHAT = "#64748B"
# Thanh điều hướng bên trái (customtkinter)
MAU_THANH_BEN = "#0F1E3D"
MAU_THANH_BEN_HOVER = "#1E3A8A"
MAU_VIEN = "#E2E8F0"
KHOANG_CACH = 8
CHIEU_CAO_DONG = 28
THOI_LUONG_PHONG_VAN_PHUT = 60

# Thời gian khóa tài khoản sau nhiều lần đăng nhập sai
SO_LAN_DANG_NHAP_TOI_DA = 5
SO_GIAY_KHOA = 120

# Phân trang / giới hạn hiển thị
SO_DONG_CUOI_NHAT_KY = 100
GIOI_HAN_NHAP = 20


def ap_dung_thu_muc_du_lieu(thu_muc_du_lieu: str) -> None:
    """Đổi thư mục dữ liệu (dùng cho tham số dòng lệnh ``--data-dir``)."""
    global THU_MUC_DU_LIEU, THU_MUC_SAO_LUU, THU_MUC_XUAT, THU_MUC_NHAT_KY, TEP_NHAT_KY, THU_MUC_CV
    global TEP_NGUOI_DUNG, TEP_VI_TRI, TEP_UNG_VIEN
    global TEP_HO_SO, TEP_PHONG_VAN, TEP_CONG_VIEC_CRAWL, TEP_CONG_VIEC_OFFLINE
    global TEP_MAT_KHAU_QUAN_TRI

    THU_MUC_DU_LIEU = os.path.abspath(thu_muc_du_lieu)
    THU_MUC_SAO_LUU = os.path.join(THU_MUC_DU_LIEU, "backup")
    THU_MUC_XUAT = os.path.join(THU_MUC_DU_LIEU, "exports")
    THU_MUC_NHAT_KY = os.path.join(THU_MUC_DU_LIEU, "logs")
    THU_MUC_CV = os.path.join(THU_MUC_DU_LIEU, "cv")
    TEP_NHAT_KY = os.path.join(THU_MUC_NHAT_KY, "activity.log")
    TEP_NGUOI_DUNG = os.path.join(THU_MUC_DU_LIEU, "users.json")
    TEP_VI_TRI = os.path.join(THU_MUC_DU_LIEU, "positions.json")
    TEP_UNG_VIEN = os.path.join(THU_MUC_DU_LIEU, "candidates.json")
    TEP_HO_SO = os.path.join(THU_MUC_DU_LIEU, "applications.json")
    TEP_PHONG_VAN = os.path.join(THU_MUC_DU_LIEU, "interviews.json")
    TEP_CONG_VIEC_CRAWL = os.path.join(THU_MUC_DU_LIEU, "crawled_jobs.json")
    TEP_CONG_VIEC_OFFLINE = os.path.join(THU_MUC_DU_LIEU, "crawled_jobs_offline.json")
    TEP_MAT_KHAU_QUAN_TRI = os.path.join(THU_MUC_DU_LIEU, "FIRST_RUN_ADMIN.txt")


def dam_bao_thu_muc() -> None:
    """Tạo các thư mục cần thiết nếu chưa có."""
    for path in (THU_MUC_DU_LIEU, THU_MUC_SAO_LUU, THU_MUC_XUAT, THU_MUC_NHAT_KY, THU_MUC_CV):
        os.makedirs(path, exist_ok=True)
