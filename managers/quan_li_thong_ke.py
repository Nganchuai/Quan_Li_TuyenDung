"""``StatisticsManager`` – thống kê funnel, nguồn ứng viên, tỷ lệ đạt."""

from __future__ import annotations

from datetime import date

from hang_so import (
    RESULT_PASS,
    SOURCES,
    STAGES,
    TERMINAL_STATUS,
)
from utils.kiem_tra_du_lieu import doc_ngay_hoac_none


class QuanLiThongKe:
    """Tổng hợp số liệu từ các Manager (không đọc file trực tiếp)."""

    def __init__(
        self,
        quan_li_ho_so,
        quan_li_ung_vien,
        quan_li_vi_tri,
        quan_li_phong_van=None,
    ) -> None:
        self._cac_ho_so = quan_li_ho_so
        self._cac_ung_vien = quan_li_ung_vien
        self._cac_vi_tri = quan_li_vi_tri
        self._cac_phong_van = quan_li_phong_van

    # ------------------------------------------------------------------
    def tien_do_nhan_vien(self, cac_nhan_vien) -> list[dict]:
        """Tiến độ từng nhân viên tuyển dụng (dành cho Quản trị viên)."""
        dem_pv: dict[str, int] = {}
        for muc in (self._cac_phong_van.sap_toi(7) if self._cac_phong_van is not None else []):
            dem_pv[muc.ho_so_id] = dem_pv.get(muc.ho_so_id, 0) + 1
        ket_qua = []
        for nhan_vien in cac_nhan_vien:
            cac_vi_tri = [v for v in self._cac_vi_tri.items if v.nguoi_phu_trach == nhan_vien.ten_dang_nhap]
            ids = {v.id for v in cac_vi_tri}
            cac_ho_so = [h for h in self._cac_ho_so.items if h.vi_tri_id in ids]
            ket_qua.append({
                "username": nhan_vien.ten_dang_nhap,
                "name": nhan_vien.ho_ten,
                "positions": len(cac_vi_tri),
                "in_progress": sum(1 for h in cac_ho_so if not h.da_ket_thuc),
                "hired": sum(1 for h in cac_ho_so if h.trang_thai == "Đã tuyển"),
                "target": sum(v.so_luong for v in cac_vi_tri),
                "upcoming": sum(dem_pv.get(h.id, 0) for h in cac_ho_so),
            })
        return ket_qua

    # ------------------------------------------------------------------
    def _loc_apps(
        self,
        vi_tri_id: str = "",
        ngay_from=None,
        ngay_to=None,
    ) -> list:
        bat_dau = doc_ngay_hoac_none(ngay_from)
        ket_thuc = doc_ngay_hoac_none(ngay_to)
        cac_ho_so = (
            self._cac_ho_so.theo_vi_tri(vi_tri_id)
            if vi_tri_id
            else list(self._cac_ho_so.items)
        )
        cac_ket_qua = []
        for ho_so in cac_ho_so:
            da_ung_tuyen = ho_so.ngay_ung_tuyen
            if bat_dau and da_ung_tuyen < bat_dau:
                continue
            if ket_thuc and da_ung_tuyen > ket_thuc:
                continue
            cac_ket_qua.append(ho_so)
        return cac_ket_qua

    @staticmethod
    def _reached_cac_giai_doan(ho_so) -> set[str]:
        reached = {ban_ghi.giai_doan for ban_ghi in ho_so.lich_su}
        reached.add(ho_so.giai_doan)
        return reached

    # ------------------------------------------------------------------
    def phieu(
        self,
        vi_tri_id: str = "",
        ngay_from=None,
        ngay_to=None,
    ) -> list[dict]:
        """Số hồ sơ đạt tới từng giai đoạn + tỷ lệ chuyển đổi (mục 7.4)."""
        cac_ho_so = self._loc_apps(vi_tri_id, ngay_from, ngay_to)
        tong = len(cac_ho_so)
        cac_so_luong = []
        for giai_doan in STAGES:
            cac_so_luong.append(
                sum(1 for ho_so in cac_ho_so if giai_doan in self._reached_cac_giai_doan(ho_so))
            )

        phieu = []
        for index, giai_doan in enumerate(STAGES):
            count = cac_so_luong[index]
            previous = cac_so_luong[index - 1] if index > 0 else count
            chuyen_doi = (count / previous * 100) if index > 0 and previous else (
                100.0 if index == 0 and count else 0.0
            )
            phieu.append(
                {
                    "stage": giai_doan,
                    "count": count,
                    "rate": (count / tong * 100) if tong else 0.0,
                    "conversion": chuyen_doi,
                    "total": tong,
                }
            )
        return phieu

    # ------------------------------------------------------------------
    def tom_tat(
        self,
        vi_tri_id: str = "",
        ngay_from=None,
        ngay_to=None,
    ) -> dict:
        cac_ho_so = self._loc_apps(vi_tri_id, ngay_from, ngay_to)
        tong = len(cac_ho_so)
        hired = len([muc for muc in cac_ho_so if muc.trang_thai == "Đã tuyển"])
        rejected = len([muc for muc in cac_ho_so if muc.trang_thai == "Bị loại"])
        withdrawn = len([muc for muc in cac_ho_so if muc.trang_thai == "Rút hồ sơ"])
        in_tien_trinh = len([muc for muc in cac_ho_so if muc.trang_thai == "Đang xử lý"])

        thong_ke_nguon = self.thong_ke_nguon(vi_tri_id, ngay_from, ngay_to)
        best_nguon = thong_ke_nguon[0] if thong_ke_nguon and thong_ke_nguon[0]["applied"] else None

        cac_phong_van = self._phong_van_thong_ke(vi_tri_id)

        return {
            "total_applications": tong,
            "hired": hired,
            "rejected": rejected,
            "withdrawn": withdrawn,
            "in_progress": in_tien_trinh,
            "hire_rate": (hired / tong * 100) if tong else 0.0,
            "total_candidates": len(self._cac_ung_vien.items),
            "total_positions": len(self._cac_vi_tri.items),
            "open_positions": len(self._cac_vi_tri.mo_vi_tri()),
            "total_interviews": cac_phong_van["total"],
            "done_interviews": cac_phong_van["done"],
            "upcoming_interviews": cac_phong_van["upcoming"],
            "average_score": cac_phong_van["average_score"],
            "best_source": best_nguon,
            "sources": thong_ke_nguon,
        }

    # ------------------------------------------------------------------
    def thong_ke_nguon(
        self,
        vi_tri_id: str = "",
        ngay_from=None,
        ngay_to=None,
    ) -> list[dict]:
        """Số lượng và tỷ lệ đạt theo nguồn ứng viên (F09)."""
        cac_ho_so = self._loc_apps(vi_tri_id, ngay_from, ngay_to)
        cac_nhom: dict[str, dict] = {
            nguon: {"source": nguon, "applied": 0, "hired": 0, "rate": 0.0}
            for nguon in SOURCES
        }

        for ho_so in cac_ho_so:
            ung_vien = self._cac_ung_vien.tim(ho_so.ung_vien_id)
            nguon = ung_vien.nguon if ung_vien else SOURCES[-1]
            nhom = cac_nhom.setdefault(
                nguon, {"source": nguon, "applied": 0, "hired": 0, "rate": 0.0}
            )
            nhom["applied"] += 1
            if ho_so.trang_thai == "Đã tuyển":
                nhom["hired"] += 1

        for nhom in cac_nhom.values():
            nhom["rate"] = (
                nhom["hired"] / nhom["applied"] * 100 if nhom["applied"] else 0.0
            )

        return sorted(
            cac_nhom.values(),
            key=lambda nhom: (nhom["hired"], nhom["applied"]),
            reverse=True,
        )

    # ------------------------------------------------------------------
    def thong_ke_vong(self, vi_tri_id: str = "") -> dict:
        """Tỷ lệ đạt của các vòng phỏng vấn đã có đánh giá (lọc theo vị trí nếu có)."""
        if self._cac_phong_van is None:
            return {"total": 0, "passed": 0, "failed": 0, "rate": 0.0}
        nguon = (self._cac_phong_van.theo_vi_tri(vi_tri_id) if vi_tri_id
                 else self._cac_phong_van.items)
        evaluated = [phong_van for phong_van in nguon if phong_van.danh_gia is not None]
        passed = len(
            [muc for muc in evaluated if muc.danh_gia.result == RESULT_PASS]
        )
        tong = len(evaluated)
        return {
            "total": tong,
            "passed": passed,
            "failed": tong - passed,
            "rate": (passed / tong * 100) if tong else 0.0,
        }

    def thong_ke_vi_tri(self) -> list[dict]:
        """Số hồ sơ / số tuyển được theo từng vị trí."""
        cac_dong = []
        for vi_tri in sorted(self._cac_vi_tri.items, key=lambda muc: muc.id):
            cac_ho_so = self._cac_ho_so.theo_vi_tri(vi_tri.id)
            cac_dong.append(
                {
                    "id": vi_tri.id,
                    "title": vi_tri.title,
                    "department": vi_tri.phong_ban,
                    "applications": len(cac_ho_so),
                    "active": len([ung_dung for ung_dung in cac_ho_so if not ung_dung.da_ket_thuc]),
                    "hired": len([ung_dung for ung_dung in cac_ho_so if ung_dung.trang_thai == "Đã tuyển"]),
                    "open": vi_tri.dang_mo(),
                    "status": vi_tri.trang_thai,
                }
            )
        return cac_dong

    # ------------------------------------------------------------------
    def _phong_van_thong_ke(self, vi_tri_id: str = "") -> dict:
        if self._cac_phong_van is None:
            return {"total": 0, "done": 0, "upcoming": 0, "average_score": None}
        from datetime import datetime

        items = (
            self._cac_phong_van.theo_vi_tri(vi_tri_id)
            if vi_tri_id
            else list(self._cac_phong_van.items)
        )
        now = datetime.now()
        done = [muc for muc in items if muc.danh_gia is not None]
        sap_toi = [
            muc for muc in items
            if muc.when and muc.when >= now and not muc.la_da_huy
        ]
        cac_diem = [muc.danh_gia.diem for muc in done if muc.danh_gia]
        return {
            "total": len(items),
            "done": len(done),
            "upcoming": len(sap_toi),
            "average_score": (sum(cac_diem) / len(cac_diem)) if cac_diem else None,
        }

    # ------------------------------------------------------------------
    def phan_ra_trang_thai(self, vi_tri_id: str = "") -> dict[str, int]:
        cac_ho_so = (
            self._cac_ho_so.theo_vi_tri(vi_tri_id)
            if vi_tri_id
            else list(self._cac_ho_so.items)
        )
        result = {trang_thai: 0 for trang_thai in ("Đang xử lý", *TERMINAL_STATUS)}
        for ho_so in cac_ho_so:
            result[ho_so.trang_thai] = result.get(ho_so.trang_thai, 0) + 1
        return result

    @staticmethod
    def nhan_ky_hien_tai(ngay_from=None, ngay_to=None) -> str:
        bat_dau = doc_ngay_hoac_none(ngay_from)
        ket_thuc = doc_ngay_hoac_none(ngay_to) or date.today()
        if bat_dau:
            return f"{bat_dau.strftime('%d/%m/%Y')} – {ket_thuc.strftime('%d/%m/%Y')}"
        return f"Toàn bộ dữ liệu đến {ket_thuc.strftime('%d/%m/%Y')}"
