"""Custom widgets dùng lại trong các màn hình."""

from __future__ import annotations

from ui.widgets.the_ung_vien import TheUngVien
from ui.widgets.bieu_do import BieuDoPhieu, BieuDoNguon
from ui.widgets.o_nhap_co_nhan import (
    CO_TKCALENDAR,
    HopChonCoNhan,
    ONgayCoNhan,
    ONhapCoNhan,
    OSoCoNhan,
    lay_van_ban,
    tao_van_ban_cuon,
    dat_van_ban,
)
from ui.widgets.bang import BangDuLieu, tao_sap_xep

__all__ = [
    "TheUngVien",
    "BieuDoPhieu",
    "BieuDoNguon",
    "ONhapCoNhan",
    "HopChonCoNhan",
    "ONgayCoNhan",
    "OSoCoNhan",
    "CO_TKCALENDAR",
    "BangDuLieu",
    "tao_sap_xep",
    "tao_van_ban_cuon",
    "dat_van_ban",
    "lay_van_ban",
]
