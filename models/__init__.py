"""Các lớp dữ liệu (models) của ứng dụng."""

from __future__ import annotations

from models.ho_so_ung_tuyen import HoSoUngTuyen, BanGhiGiaiDoan
from models.thuc_the_co_so import ThucTheCoSo
from models.ung_vien import UngVien
from models.danh_gia import DanhGia
from models.phong_van import PhongVan, PhongVanNgoaiTuyen, PhongVanTrucTuyen
from models.vi_tri import ViTri
from models.nguoi_dung import NguoiDungQuanTri, NguoiDungTuyenDung, NguoiDung

__all__ = [
    "ThucTheCoSo",
    "ViTri",
    "UngVien",
    "HoSoUngTuyen",
    "BanGhiGiaiDoan",
    "PhongVan",
    "PhongVanTrucTuyen",
    "PhongVanNgoaiTuyen",
    "DanhGia",
    "NguoiDung",
    "NguoiDungQuanTri",
    "NguoiDungTuyenDung",
]
