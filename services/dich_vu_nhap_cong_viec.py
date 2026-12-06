"""``JobImportService`` – lấy dữ liệu việc làm từ API công khai (F12).

Có 3 chế độ:
1. Gọi API Remotive (JSON công khai) bằng ``requests``.
2. Dùng dữ liệu đã lưu trong ``crawled_jobs.json``.
3. Dùng file offline dự phòng ``crawled_jobs_offline.json`` khi không có mạng.
"""

from __future__ import annotations

import html
import json
import os
import re
from datetime import date, datetime, timedelta

import cau_hinh
from models.vi_tri import ViTri
from storage.kho_du_lieu_json import KhoDuLieuJson
from utils.ngoai_le import LoiNghiepVu, LoiLuuTru
from utils.nhat_ky import lay_logger, ghi_nhat_ky
from utils.kiem_tra_du_lieu import cat_ngan

_OFFLINE_CAC_CONG_VIEC: tuple[dict, ...] = (
    {
        "external_id": "off-001",
        "title": "Junior Python Developer",
        "company": "TechVN",
        "location": "Hồ Chí Minh",
        "job_type": "full_time",
        "category": "Software Development",
        "salary": "12 - 18 triệu",
        "tags": ["Python", "Django", "SQL", "Git"],
        "description": "Phát triển API và ứng dụng nội bộ bằng Python/Django, làm việc cùng nhóm 5 người.",
        "url": "https://example.com/jobs/off-001",
    },
    {
        "external_id": "off-002",
        "title": "Data Analyst (Power BI)",
        "company": "DataHub",
        "location": "Hà Nội",
        "job_type": "full_time",
        "category": "Data Analysis",
        "salary": "15 - 22 triệu",
        "tags": ["SQL", "Power BI", "Excel", "Python"],
        "description": "Xây dựng dashboard, phân tích dữ liệu bán hàng và báo cáo tuần/tháng.",
        "url": "https://example.com/jobs/off-002",
    },
    {
        "external_id": "off-003",
        "title": "Frontend Engineer",
        "company": "WebSoft",
        "location": "Remote",
        "job_type": "full_time",
        "category": "Software Development",
        "salary": "Thỏa thuận",
        "tags": ["JavaScript", "React", "HTML", "CSS"],
        "description": "Phát triển giao diện web với React, phối hợp cùng designer và backend.",
        "url": "https://example.com/jobs/off-003",
    },
    {
        "external_id": "off-004",
        "title": "Chuyên viên Marketing Online",
        "company": "GrowthLab",
        "location": "Đà Nẵng",
        "job_type": "full_time",
        "category": "Marketing",
        "salary": "10 - 15 triệu",
        "tags": ["SEO", "Facebook Ads", "Giao tiếp"],
        "description": "Lên kế hoạch nội dung, chạy quảng cáo và đo lường hiệu quả chiến dịch.",
        "url": "https://example.com/jobs/off-004",
    },
    {
        "external_id": "off-005",
        "title": "Nhân viên Kinh doanh",
        "company": "SalePro",
        "location": "Hồ Chí Minh",
        "job_type": "full_time",
        "category": "Sales",
        "salary": "8 - 20 triệu",
        "tags": ["Giao tiếp", "Excel"],
        "description": "Tư vấn khách hàng, chăm sóc khách hàng cũ và đạt chỉ tiêu doanh số.",
        "url": "https://example.com/jobs/off-005",
    },
    {
        "external_id": "off-006",
        "title": "Chuyên viên Tuyển dụng",
        "company": "HR Solutions",
        "location": "Hà Nội",
        "job_type": "full_time",
        "category": "Human Resources",
        "salary": "9 - 13 triệu",
        "tags": ["Giao tiếp", "Excel", "Quản lý dự án"],
        "description": "Tìm kiếm ứng viên, sàng lọc CV và phối hợp tổ chức phỏng vấn.",
        "url": "https://example.com/jobs/off-006",
    },
    {
        "external_id": "off-007",
        "title": "Backend Engineer (Python)",
        "company": "Cloudify",
        "location": "Remote",
        "job_type": "full_time",
        "category": "Software Development",
        "salary": "20 - 30 triệu",
        "tags": ["Python", "FastAPI", "SQL", "Git"],
        "description": "Thiết kế microservice, tối ưu truy vấn và triển khai CI/CD.",
        "url": "https://example.com/jobs/off-007",
    },
    {
        "external_id": "off-008",
        "title": "Customer Support Specialist",
        "company": "HelpDesk",
        "location": "Hồ Chí Minh",
        "job_type": "full_time",
        "category": "Customer Service",
        "salary": "8 - 11 triệu",
        "tags": ["Giao tiếp", "Tiếng Anh"],
        "description": "Hỗ trợ khách hàng qua email/chat, xử lý khiếu nại và phối hợp kỹ thuật.",
        "url": "https://example.com/jobs/off-008",
    },
)


class DichVuNhapCongViec:
    """Lấy, làm sạch và lưu danh sách tin tuyển dụng từ nguồn ngoài."""

    URL_API = "https://remotive.com/api/remote-jobs"

    def __init__(
        self,
        kho: KhoDuLieuJson | None = None,
        tep_offline: str | None = None,
    ) -> None:
        self._kho = kho or KhoDuLieuJson(cau_hinh.TEP_CONG_VIEC_CRAWL, "crawled_jobs.json")
        self._offline_tep = tep_offline or cau_hinh.TEP_CONG_VIEC_OFFLINE
        self._nhat_ky = lay_logger("job_import")

    # ------------------------------------------------------------------
    def lay_du_lieu(
        self,
        limit: int = cau_hinh.GIOI_HAN_NHAP,
        use_offline: bool = False,
        search: str = "",
    ) -> tuple[list[dict], str]:
        """Trả về ``(danh sách job, nguồn dữ liệu)``."""
        if use_offline:
            cac_cong_viec = self.tai_da_luu_dem() or self.tai_offline()
            return self._loc(cac_cong_viec, search)[: max(1, limit)], "dữ liệu offline"

        try:
            cac_cong_viec = self._fetch_online(limit, search)
            nguon = "API Remotive"
        except LoiNghiepVu as exc:
            self._nhat_ky.warning("Không lấy được dữ liệu online: %s", exc)
            raise
        self.luu(cac_cong_viec)
        return cac_cong_viec, nguon

    # ------------------------------------------------------------------
    def _fetch_online(self, limit: int, search: str = "") -> list[dict]:
        try:
            import requests
        except ImportError as exc:  # pragma: no cover
            raise LoiNghiepVu(
                "Chưa cài thư viện requests. Chạy: pip install requests, "
                "hoặc dùng nút “Dùng dữ liệu offline”."
            ) from exc

        params = {}
        if search.strip():
            params["search"] = search.strip()

        try:
            response = requests.get(
                self.URL_API,
                params=params,
                timeout=10,
                headers={"User-Agent": "RecruitmentApp/1.0 (bài tập học phần)"},
            )
            response.raise_for_status()
        except requests.exceptions.Timeout as exc:
            raise LoiNghiepVu(
                "Nguồn dữ liệu phản hồi quá chậm, vui lòng thử lại sau "
                "hoặc dùng dữ liệu offline."
            ) from exc
        except requests.exceptions.ConnectionError as exc:
            raise LoiNghiepVu(
                "Không có kết nối mạng. Bạn có thể dùng nút “Dùng dữ liệu offline” "
                "để xem dữ liệu mẫu."
            ) from exc
        except requests.exceptions.HTTPError as exc:
            trang_thai = getattr(exc.response, "status_code", "?")
            raise LoiNghiepVu(f"Máy chủ trả lỗi {trang_thai}. Vui lòng thử lại sau.") from exc
        except requests.exceptions.RequestException as exc:
            raise LoiNghiepVu(f"Lỗi khi gọi API: {exc}") from exc

        try:
            payload = response.json()
        except ValueError as exc:
            raise LoiNghiepVu("Dữ liệu nhận được không hợp lệ (không phải JSON).") from exc

        cac_cong_viec_tho = payload.get("jobs") if isinstance(payload, dict) else payload
        if not isinstance(cac_cong_viec_tho, list):
            raise LoiNghiepVu("Dữ liệu nhận được không đúng cấu trúc mong đợi.")

        return self._normalize(cac_cong_viec_tho, limit)

    # ------------------------------------------------------------------
    def _normalize(self, cac_cong_viec_tho: list[dict], limit: int) -> list[dict]:
        cleaned: list[dict] = []
        seen: set[str] = set()
        skipped = 0
        nhap_luc = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for muc in cac_cong_viec_tho:
            if not isinstance(muc, dict):
                skipped += 1
                continue
            title = self._lam_sach_van_ban(muc.get("title"))
            cong_ty = self._lam_sach_van_ban(muc.get("company_name") or muc.get("company"))
            if not title or not cong_ty:
                skipped += 1
                continue

            external_id = str(muc.get("id") or muc.get("external_id") or "").strip()
            if not external_id:
                external_id = f"gen-{abs(hash(title + cong_ty)) % 1_000_000}"
            if external_id in seen:
                continue
            seen.add(external_id)

            tags = muc.get("tags") or []
            if isinstance(tags, str):
                tags = [nhan_the.strip() for nhan_the in tags.split(",") if nhan_the.strip()]
            tags = [self._lam_sach_van_ban(nhan_the) for nhan_the in tags][:8]

            cleaned.append(
                {
                    "external_id": external_id,
                    "title": title,
                    "company": cong_ty,
                    "location": self._lam_sach_van_ban(
                        muc.get("candidate_required_location") or muc.get("location")
                    ),
                    "job_type": self._lam_sach_van_ban(muc.get("job_type")),
                    "category": self._lam_sach_van_ban(muc.get("category")),
                    "salary": self._lam_sach_van_ban(muc.get("salary")),
                    "tags": tags,
                    "description": cat_ngan(self._lam_sach_van_ban(muc.get("description")), 500),
                    "url": self._lam_sach_van_ban(muc.get("url")),
                    "source": "Remotive",
                    "imported_at": nhap_luc,
                }
            )
            if len(cleaned) >= limit:
                break

        if skipped:
            self._nhat_ky.info("Đã bỏ qua %d bản ghi thiếu dữ liệu", skipped)
        self._nhat_ky.info("Làm sạch được %d tin tuyển dụng", len(cleaned))
        return cleaned

    @staticmethod
    def _lam_sach_van_ban(gia_tri) -> str:
        if gia_tri is None:
            return ""
        text = html.unescape(str(gia_tri))
        text = re.sub(r"<[^>]+>", " ", text)
        return " ".join(text.split())

    # ------------------------------------------------------------------
    def luu(self, cac_cong_viec: list[dict]) -> None:
        if not cac_cong_viec:
            return
        try:
            self._kho.luu(cac_cong_viec)
        except LoiLuuTru:
            raise
        ghi_nhat_ky("system", "IMPORT JOB", f"{len(cac_cong_viec)} tin từ API/offline")

    def tai_da_luu_dem(self) -> list[dict]:
        try:
            du_lieu = self._kho.load()
        except LoiLuuTru as exc:
            self._nhat_ky.warning("Không đọc được crawled_jobs.json: %s", exc)
            return []
        return [muc for muc in du_lieu if isinstance(muc, dict)]

    def tai_offline(self) -> list[dict]:
        if not os.path.exists(self._offline_tep):
            self.dam_bao_du_lieu_offline()
        try:
            with open(self._offline_tep, "r", encoding="utf-8") as handle:
                du_lieu = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            self._nhat_ky.warning("Không đọc được dữ liệu offline: %s", exc)
            return [dict(cong_viec) for cong_viec in _OFFLINE_CAC_CONG_VIEC]
        return [muc for muc in du_lieu if isinstance(muc, dict)]

    def dam_bao_du_lieu_offline(self) -> str:
        """Tạo file dữ liệu offline mẫu nếu chưa có; trả về đường dẫn."""
        if os.path.exists(self._offline_tep):
            return self._offline_tep
        try:
            os.makedirs(os.path.dirname(self._offline_tep), exist_ok=True)
            with open(self._offline_tep, "w", encoding="utf-8") as handle:
                json.dump(list(_OFFLINE_CAC_CONG_VIEC), handle, ensure_ascii=False, indent=2)
        except OSError as exc:  # pragma: no cover
            self._nhat_ky.warning("Không tạo được file offline: %s", exc)
        return self._offline_tep

    @staticmethod
    def _loc(cac_cong_viec: list[dict], search: str) -> list[dict]:
        needle = (search or "").strip().lower()
        if not needle:
            return cac_cong_viec
        return [
            cong_viec for cong_viec in cac_cong_viec
            if needle in str(cong_viec.get("title", "")).lower()
            or needle in str(cong_viec.get("company", "")).lower()
        ]

    # ------------------------------------------------------------------
    def to_vi_tri(self, cong_viec: dict) -> ViTri:
        """Chuyển một tin tuyển dụng đã làm sạch thành ``Position`` (gợi ý)."""
        danh_muc = str(cong_viec.get("category") or "").lower()
        phong_ban = "Khác"
        mapping = (
            (("software", "developer", "engineer", "data", "it", "python"), "Công nghệ"),
            (("sales", "business"), "Kinh doanh"),
            (("marketing", "seo", "content"), "Marketing"),
            (("human resources", "hr", "recruit"), "Nhân sự"),
            (("finance", "accounting"), "Kế toán"),
            (("customer", "support"), "Chăm sóc khách hàng"),
        )
        for keywords, name in mapping:
            if any(tu_khoa in danh_muc for tu_khoa in keywords):
                phong_ban = name
                break

        tags = [str(nhan_the) for nhan_the in cong_viec.get("tags") or [] if str(nhan_the).strip()]
        mo_ta_parts = [
            f"{cong_viec.get('company', '')} – {cong_viec.get('location', '')}".strip(" –"),
            str(cong_viec.get("description") or ""),
        ]
        if cong_viec.get("url"):
            mo_ta_parts.append(f"Nguồn: {cong_viec['url']}")
        if cong_viec.get("salary"):
            mo_ta_parts.append(f"Lương tham khảo: {cong_viec['salary']}")

        return ViTri(
            title=str(cong_viec.get("title") or "Vị trí chưa đặt tên"),
            phong_ban=phong_ban,
            so_luong=1,
            requirements=tags[:6],
            luong_toi_thieu=0,
            luong_toi_da=0,
            ngay_mo=date.today(),
            han_chot=date.today() + timedelta(days=30),
            trang_thai="Đang tuyển",
            mo_ta="\n".join(part for part in mo_ta_parts if part),
        )
