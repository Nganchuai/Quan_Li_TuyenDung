"""Các dịch vụ: báo cáo, dữ liệu mẫu, lấy việc làm từ API."""

from __future__ import annotations

from services.dich_vu_nhap_cong_viec import DichVuNhapCongViec
from services.dich_vu_bao_cao import DichVuBaoCao
from services.tao_du_lieu_mau import TaoDuLieuMau

__all__ = ["DichVuBaoCao", "TaoDuLieuMau", "DichVuNhapCongViec"]
