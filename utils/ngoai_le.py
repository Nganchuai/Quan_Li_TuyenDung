"""Hệ ngoại lệ tùy chỉnh của ứng dụng (mục 9.3 trong tài liệu thiết kế)."""

from __future__ import annotations


class LoiTuyenDung(Exception):
    """Lớp gốc cho mọi lỗi nghiệp vụ của ứng dụng."""


class LoiKiemTra(LoiTuyenDung):
    """Dữ liệu nhập vào không hợp lệ."""


class LoiTrungLap(LoiTuyenDung):
    """Trùng mã, trùng email, trùng tên đăng nhập..."""


class LoiKhongTimThay(LoiTuyenDung):
    """Không tìm thấy bản ghi."""


class TuChoiQuyen(LoiTuyenDung):
    """Người dùng hiện tại không đủ quyền thực hiện hành động."""


class LoiLuuTru(LoiTuyenDung):
    """Lỗi đọc/ghi file dữ liệu JSON."""


class LoiNghiepVu(LoiTuyenDung):
    """Vi phạm quy tắc nghiệp vụ (pipeline, lịch phỏng vấn...)."""
