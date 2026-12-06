"""``ReportService`` – xuất báo cáo CSV / JSON / TXT (F10)."""

from __future__ import annotations

import csv
import json
import os
from datetime import date, datetime

import cau_hinh
from hang_so import CSV_ENCODING, JSON_ENCODING, STAGES
from utils.ngoai_le import LoiLuuTru
from utils.nhat_ky import lay_logger, ghi_nhat_ky
from utils.kiem_tra_du_lieu import ngay_sang_chuoi, dinh_dang_phan_tram


class DichVuBaoCao:
    """Tạo các file báo cáo trong thư mục ``data/exports/``."""

    def __init__(
        self,
        quan_li_ung_vien,
        quan_li_ho_so,
        quan_li_vi_tri,
        quan_li_thong_ke,
        thu_muc_xuat: str | None = None,
    ) -> None:
        self._cac_ung_vien = quan_li_ung_vien
        self._cac_ho_so = quan_li_ho_so
        self._cac_vi_tri = quan_li_vi_tri
        self._thong_ke = quan_li_thong_ke
        self._xuat_dir = os.path.abspath(thu_muc_xuat or cau_hinh.THU_MUC_XUAT)
        self._nhat_ky = lay_logger("report")

    # ------------------------------------------------------------------
    @property
    def thu_muc_xuat(self) -> str:
        return self._xuat_dir

    def _ensure_dir(self) -> None:
        os.makedirs(self._xuat_dir, exist_ok=True)

    @staticmethod
    def _stamp() -> str:
        return date.today().strftime("%Y%m%d")

    def _duong_dan(self, tien_to: str, phan_mo_rong: str) -> str:
        self._ensure_dir()
        return os.path.join(self._xuat_dir, f"{tien_to}_{self._stamp()}.{phan_mo_rong}")

    def _nhat_ky_xuat(self, path: str) -> None:
        ghi_nhat_ky("system", "XUẤT BÁO CÁO", os.path.basename(path))
        self._nhat_ky.info("Đã xuất báo cáo %s", path)

    # ------------------------------------------------------------------
    def _ho_so_cac_dong(self, vi_tri_id: str = "") -> list[dict]:
        cac_ho_so = (
            self._cac_ho_so.theo_vi_tri(vi_tri_id)
            if vi_tri_id
            else list(self._cac_ho_so.items)
        )
        cac_dong = []
        for ho_so in cac_ho_so:
            ung_vien = self._cac_ung_vien.tim(ho_so.ung_vien_id)
            vi_tri = self._cac_vi_tri.tim(ho_so.vi_tri_id)
            cac_dong.append(
                {
                    "application_id": ho_so.id,
                    "candidate_id": ho_so.ung_vien_id,
                    "full_name": ung_vien.ho_ten if ung_vien else "(đã xóa)",
                    "email": ung_vien.email if ung_vien else "",
                    "phone": ung_vien.dien_thoai if ung_vien else "",
                    "position": vi_tri.title if vi_tri else "(đã xóa)",
                    "source": ung_vien.nguon if ung_vien else "",
                    "stage": ho_so.giai_doan,
                    "status": ho_so.trang_thai,
                    "result": ho_so.ket_qua_hien_tai,
                    "applied_date": ngay_sang_chuoi(ho_so.ngay_ung_tuyen),
                }
            )
        cac_dong.sort(key=lambda row: row["application_id"])
        return cac_dong

    # ------------------------------------------------------------------
    def xuat_ung_vien_csv(self, vi_tri_id: str = "") -> str:
        """CSV danh sách ứng viên + trạng thái pipeline (mở được bằng Excel)."""
        path = self._duong_dan("candidates", "csv")
        cac_dong = self._ho_so_cac_dong(vi_tri_id)
        cac_tieu_de = [
            "Mã hồ sơ", "Mã ứng viên", "Họ tên", "Email", "Số điện thoại",
            "Vị trí", "Nguồn", "Giai đoạn", "Trạng thái", "Kết quả vòng", "Ngày nộp",
        ]
        try:
            with open(path, "w", encoding=CSV_ENCODING, newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(cac_tieu_de)
                for row in cac_dong:
                    writer.writerow(
                        [
                            row["application_id"], row["candidate_id"], row["full_name"],
                            row["email"], row["phone"], row["position"], row["source"],
                            row["stage"], row["status"], row["result"], row["applied_date"],
                        ]
                    )
        except OSError as exc:
            raise LoiLuuTru(f"Không ghi được file CSV: {exc}") from exc
        self._nhat_ky_xuat(path)
        return path

    def xuat_tien_trinh_csv(self, vi_tri_id: str = "") -> str:
        """CSV số lượng mỗi giai đoạn + tỷ lệ chuyển đổi."""
        path = self._duong_dan("pipeline", "csv")
        phieu = self._thong_ke.phieu(vi_tri_id)
        try:
            with open(path, "w", encoding=CSV_ENCODING, newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["Giai đoạn", "Số hồ sơ", "Tỷ lệ trên tổng (%)", "Tỷ lệ chuyển đổi (%)"])
                for row in phieu:
                    writer.writerow(
                        [
                            row["stage"], row["count"],
                            f"{row['rate']:.1f}", f"{row['conversion']:.1f}",
                        ]
                    )
                tom_tat = self._thong_ke.tom_tat(vi_tri_id)
                writer.writerow([])
                writer.writerow(["Tổng hồ sơ", tom_tat["total_applications"]])
                writer.writerow(["Đã tuyển", tom_tat["hired"]])
                writer.writerow(["Tỷ lệ đạt (%)", f"{tom_tat['hire_rate']:.1f}"])
        except OSError as exc:
            raise LoiLuuTru(f"Không ghi được file CSV: {exc}") from exc
        self._nhat_ky_xuat(path)
        return path

    # ------------------------------------------------------------------
    def build_bao_cao(self, vi_tri_id: str = "", ngay_from=None, ngay_to=None) -> dict:
        """Dữ liệu báo cáo tổng hợp (dùng cho cả JSON và TXT)."""
        tom_tat = self._thong_ke.tom_tat(vi_tri_id, ngay_from, ngay_to)
        phieu = self._thong_ke.phieu(vi_tri_id, ngay_from, ngay_to)
        rounds = self._thong_ke.thong_ke_vong()
        return {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "period": self._thong_ke.nhan_ky_hien_tai(ngay_from, ngay_to),
            "position_filter": vi_tri_id or "Tất cả",
            "summary": tom_tat,
            "funnel": phieu,
            "sources": self._thong_ke.thong_ke_nguon(vi_tri_id, ngay_from, ngay_to),
            "rounds": rounds,
            "positions": self._thong_ke.thong_ke_vi_tri(),
            "candidates": self._ho_so_cac_dong(vi_tri_id),
        }

    def xuat_json(self, vi_tri_id: str = "", ngay_from=None, ngay_to=None) -> str:
        path = self._duong_dan("report", "json")
        bao_cao = self.build_bao_cao(vi_tri_id, ngay_from, ngay_to)
        try:
            with open(path, "w", encoding=JSON_ENCODING) as handle:
                json.dump(bao_cao, handle, ensure_ascii=False, indent=2)
        except OSError as exc:
            raise LoiLuuTru(f"Không ghi được file JSON: {exc}") from exc
        self._nhat_ky_xuat(path)
        return path

    def xuat_tom_tat_txt(self, vi_tri_id: str = "", ngay_from=None, ngay_to=None) -> str:
        """Báo cáo tóm tắt dạng văn bản, có biểu đồ cột bằng ký tự."""
        path = self._duong_dan("summary", "txt")
        bao_cao = self.build_bao_cao(vi_tri_id, ngay_from, ngay_to)
        tom_tat = bao_cao["summary"]
        phieu = bao_cao["funnel"]
        toi_da_dem = max((row["count"] for row in phieu), default=0)

        trung_binh_diem = tom_tat["average_score"]
        trung_binh_dong = (
            f"   - Điểm trung bình:       {trung_binh_diem:.1f}/10"
            if trung_binh_diem
            else "   - Điểm trung bình:       —"
        )

        cac_dong_van_ban = [
            "=" * 70,
            "BÁO CÁO TÓM TẮT TUYỂN DỤNG",
            f"Thời điểm xuất: {bao_cao['generated_at']}",
            f"Khoảng thời gian: {bao_cao['period']}",
            f"Vị trí: {bao_cao['position_filter']}",
            "=" * 70,
            "",
            "1. TỔNG QUAN",
            f"   - Tổng hồ sơ:            {tom_tat['total_applications']}",
            f"   - Đã tuyển:              {tom_tat['hired']}",
            f"   - Bị loại:               {tom_tat['rejected']}",
            f"   - Đang xử lý:            {tom_tat['in_progress']}",
            f"   - Tỷ lệ đạt:             {dinh_dang_phan_tram(tom_tat['hire_rate'])}",
            f"   - Tổng ứng viên:         {tom_tat['total_candidates']}",
            f"   - Vị trí đang tuyển:     {tom_tat['open_positions']}/{tom_tat['total_positions']}",
            f"   - Buổi phỏng vấn:        {tom_tat['done_interviews']}/{tom_tat['total_interviews']} đã hoàn thành",
            trung_binh_dong,
            "",
            "2. FUNNEL TUYỂN DỤNG",
        ]
        for row in phieu:
            width = int(40 * row["count"] / toi_da_dem) if toi_da_dem else 0
            bar = "█" * width
            cac_dong_van_ban.append(
                f"   {row['stage']:<20} {bar:<40} {row['count']:>3}  "
                f"({row['rate']:.1f}% tổng, chuyển đổi {row['conversion']:.1f}%)"
            )

        cac_dong_van_ban.extend(["", "3. NGUỒN ỨNG VIÊN"])
        for row in bao_cao["sources"]:
            if not row["applied"]:
                continue
            cac_dong_van_ban.append(
                f"   {row['source']:<20} {row['applied']:>3} hồ sơ, "
                f"{row['hired']:>2} tuyển được ({row['rate']:.1f}%)"
            )

        cac_dong_van_ban.extend(
            [
                "",
                "4. TỶ LỆ ĐẠT VÒNG PHỎNG VẤN",
                f"   Đã đánh giá: {bao_cao['rounds']['total']} buổi, "
                f"đạt {bao_cao['rounds']['passed']} ({bao_cao['rounds']['rate']:.1f}%)",
                "",
                "5. THEO VỊ TRÍ",
            ]
        )
        for row in bao_cao["positions"]:
            cac_dong_van_ban.append(
                f"   {row['id']}  {row['title']:<28} {row['applications']:>3} hồ sơ, "
                f"{row['hired']:>2} tuyển, {'đang mở' if row['open'] else row['status']}"
            )

        cac_dong_van_ban.extend(["", "=" * 70, "Hết báo cáo."])
        try:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("\n".join(cac_dong_van_ban))
        except OSError as exc:
            raise LoiLuuTru(f"Không ghi được file TXT: {exc}") from exc
        self._nhat_ky_xuat(path)
        return path

    # ------------------------------------------------------------------
    def xuat_tat_ca(self, vi_tri_id: str = "") -> list[str]:
        """Xuất đồng thời 4 loại báo cáo."""
        return [
            self.xuat_ung_vien_csv(vi_tri_id),
            self.xuat_tien_trinh_csv(vi_tri_id),
            self.xuat_json(vi_tri_id),
            self.xuat_tom_tat_txt(vi_tri_id),
        ]

    def nhan_giai_doan(self) -> list[str]:
        return list(STAGES)
