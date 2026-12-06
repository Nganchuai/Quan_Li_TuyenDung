"""Các lớp quản lý nghiệp vụ."""

from __future__ import annotations

from managers.quan_li_ho_so import QuanLiHoSo
from managers.quan_li_xac_thuc import QuanLiXacThuc
from managers.quan_li_co_so import QuanLiCoSo
from managers.quan_li_ung_vien import QuanLiUngVien
from managers.quan_li_phong_van import QuanLiPhongVan
from managers.quan_li_vi_tri import QuanLiViTri
from managers.quan_li_thong_ke import QuanLiThongKe

__all__ = [
    "QuanLiCoSo",
    "QuanLiViTri",
    "QuanLiUngVien",
    "QuanLiHoSo",
    "QuanLiPhongVan",
    "QuanLiXacThuc",
    "QuanLiThongKe",
]
