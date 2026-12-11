"""``SampleDataGenerator`` – sinh dữ liệu mẫu bằng module ``random`` (F11)."""

from __future__ import annotations

import os
import random
from datetime import date, datetime, timedelta

import cau_hinh
from hang_so import (
    PERMISSION_SAMPLE_GENERATE,
    RESULT_FAIL,
    RESULT_PASS,
    RESULT_PENDING,
    SKILL_POOL,
    SOURCES,
    STAGES,
)
from models.ho_so_ung_tuyen import HoSoUngTuyen, BanGhiGiaiDoan
from models.ung_vien import UngVien
from models.danh_gia import DanhGia
from models.phong_van import PhongVanNgoaiTuyen, PhongVanTrucTuyen
from models.vi_tri import ViTri
from utils.nhat_ky import lay_logger, ghi_nhat_ky
from utils.kiem_tra_du_lieu import bo_dau


class TaoDuLieuMau:
    """Sinh vị trí / ứng viên / hồ sơ / lịch phỏng vấn ngẫu nhiên nhưng nhất quán."""

    HO = ("Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Vũ", "Võ", "Đặng", "Bùi", "Đỗ", "Ngô")
    DEM = ("Văn", "Thị", "Minh", "Hữu", "Đức", "Thanh", "Quang", "Ngọc", "Thu", "Hoài", "Gia", "Bảo")
    TEN = (
        "An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Hải", "Hiếu", "Hoa", "Hùng",
        "Hương", "Khang", "Lan", "Linh", "Long", "Mai", "Nam", "Ngân", "Nhung", "Phúc",
        "Quân", "Sơn", "Tâm", "Thảo", "Trang", "Trung", "Tú", "Vy", "Yến", "Đạt",
    )
    DOMAINS = ("gmail.com", "yahoo.com", "outlook.com", "example.com")

    CAC_MAU_VI_TRI = (
        {
            "title": "Python Developer",
            "department": "Công nghệ",
            "quantity": 2,
            "requirements": ["Python", "OOP", "SQL", "Git"],
            "salary_min": 12_000_000,
            "salary_max": 20_000_000,
            "description": "Phát triển ứng dụng desktop/web bằng Python, làm việc với OOP và Git.",
        },
        {
            "title": "Frontend Developer",
            "department": "Công nghệ",
            "quantity": 2,
            "requirements": ["HTML", "CSS", "JavaScript", "React"],
            "salary_min": 10_000_000,
            "salary_max": 18_000_000,
            "description": "Xây dựng giao diện web, phối hợp với nhóm thiết kế và backend.",
        },
        {
            "title": "Chuyên viên Marketing",
            "department": "Marketing",
            "quantity": 1,
            "requirements": ["SEO", "Facebook Ads", "Giao tiếp"],
            "salary_min": 9_000_000,
            "salary_max": 15_000_000,
            "description": "Triển khai chiến dịch marketing, quản lý kênh mạng xã hội.",
        },
        {
            "title": "Nhân viên Kinh doanh",
            "department": "Kinh doanh",
            "quantity": 3,
            "requirements": ["Giao tiếp", "Excel", "Tiếng Anh"],
            "salary_min": 8_000_000,
            "salary_max": 16_000_000,
            "description": "Tư vấn khách hàng, theo dõi đơn hàng và chỉ tiêu doanh số.",
        },
        {
            "title": "Chuyên viên Nhân sự",
            "department": "Nhân sự",
            "quantity": 1,
            "requirements": ["Giao tiếp", "Excel", "Quản lý dự án"],
            "salary_min": 10_000_000,
            "salary_max": 14_000_000,
            "description": "Tuyển dụng, đào tạo và quản lý hồ sơ nhân sự.",
        },
        {
            "title": "Data Analyst",
            "department": "Công nghệ",
            "quantity": 1,
            "requirements": ["SQL", "Python", "Pandas", "Power BI"],
            "salary_min": 13_000_000,
            "salary_max": 22_000_000,
            "description": "Phân tích dữ liệu kinh doanh, xây dựng dashboard báo cáo.",
        },
    )

    def __init__(
        self,
        quan_li_vi_tri,
        quan_li_ung_vien,
        quan_li_ho_so,
        quan_li_phong_van,
        quan_li_xac_thuc=None,
    ) -> None:
        self._cac_vi_tri = quan_li_vi_tri
        self._cac_ung_vien = quan_li_ung_vien
        self._cac_ho_so = quan_li_ho_so
        self._cac_phong_van = quan_li_phong_van
        self._xac_thuc = quan_li_xac_thuc
        self._nhat_ky = lay_logger("sample")

    # ------------------------------------------------------------------
    def tao(
        self,
        so_ung_vien: int = 40,
        dat_lai: bool = False,
        seed: int | None = None,
    ) -> dict:
        """Sinh ``candidate_count`` ứng viên (và dữ liệu liên quan)."""
        if self._xac_thuc is not None:
            self._xac_thuc.yeu_cau(PERMISSION_SAMPLE_GENERATE)
        so_ung_vien = max(1, min(int(so_ung_vien), 500))
        rng = random.Random(seed)

        if dat_lai:
            self.dat_lai_du_lieu()

        if self._xac_thuc is not None:
            self._xac_thuc.dam_bao_nguoi_dung_demo()

        cac_vi_tri = self._ensure_cac_vi_tri(rng)
        self._giao_vi_tri_chua_co_nguoi()
        cac_ung_vien = self._tao_cac_ung_vien(rng, so_ung_vien)
        cac_ho_so = self._tao_cac_ho_so(rng, cac_ung_vien, cac_vi_tri)
        cac_phong_van = self._tao_cac_phong_van(rng, cac_ho_so)

        tom_tat = {
            "positions": len(cac_vi_tri),
            "candidates": len(cac_ung_vien),
            "applications": len(cac_ho_so),
            "interviews": len(cac_phong_van),
        }
        ghi_nhat_ky("system", "SINH DỮ LIỆU MẪU", str(tom_tat))
        self._nhat_ky.info("Đã sinh dữ liệu mẫu: %s", tom_tat)
        return tom_tat

    # ------------------------------------------------------------------
    def dat_lai_du_lieu(self) -> None:
        """Xóa toàn bộ vị trí / ứng viên / hồ sơ / lịch (giữ tài khoản)."""
        self._cac_phong_van.clear()
        self._cac_ho_so.clear()
        self._cac_ung_vien.clear()
        self._cac_vi_tri.clear()
        if os.path.isdir(cau_hinh.THU_MUC_CV):  # CV của các ứng viên vừa xóa
            for ten in os.listdir(cau_hinh.THU_MUC_CV):
                try:
                    os.remove(os.path.join(cau_hinh.THU_MUC_CV, ten))
                except OSError:
                    pass
        self._nhat_ky.info("Đã xóa dữ liệu cũ để sinh lại")

    # ------------------------------------------------------------------
    def _ensure_cac_vi_tri(self, rng: random.Random) -> list[ViTri]:
        existing_mo = self._cac_vi_tri.mo_vi_tri()
        if len(existing_mo) >= 3:
            return existing_mo

        today = date.today()
        cac_vi_tri = []
        for index, mau in enumerate(self.CAC_MAU_VI_TRI):
            cac_vi_tri.append(
                ViTri(
                    title=mau["title"],
                    phong_ban=mau["department"],
                    so_luong=mau["quantity"],
                    requirements=mau["requirements"],
                    luong_toi_thieu=mau["salary_min"],
                    luong_toi_da=mau["salary_max"],
                    ngay_mo=today - timedelta(days=rng.randint(5, 20)),
                    han_chot=today + timedelta(days=rng.randint(20, 60)),
                    trang_thai="Đang tuyển",
                    mo_ta=mau["description"],
                    so_nam_kinh_nghiem_toi_thieu=rng.randint(0, 2),
                )
            )
        self._cac_vi_tri.them_nhieu(cac_vi_tri, he_thong=True)
        return cac_vi_tri

    def _giao_vi_tri_chua_co_nguoi(self) -> None:
        """Chia lần lượt các vị trí chưa giao cho các nhân viên tuyển dụng mẫu."""
        if self._xac_thuc is None:
            return
        nhan_vien = [muc.ten_dang_nhap for muc in self._xac_thuc.cac_nhan_vien_tuyen_dung()]
        if not nhan_vien:
            return
        for index, vi_tri in enumerate(self._cac_vi_tri.chua_giao()):
            vi_tri.nguoi_phu_trach = nhan_vien[index % len(nhan_vien)]
        self._cac_vi_tri._luu()

    # ------------------------------------------------------------------
    def _day_du_ten(self, rng: random.Random) -> str:
        return f"{rng.choice(self.HO)} {rng.choice(self.DEM)} {rng.choice(self.TEN)}"

    def _tao_cac_ung_vien(self, rng: random.Random, count: int) -> list[UngVien]:
        cac_ung_vien = []
        used_emails: set[str] = set()
        for index in range(1, count + 1):
            name = self._day_du_ten(rng)
            slug = bo_dau(name).lower().replace(" ", ".")
            email = f"{slug}{index:03d}@{rng.choice(self.DOMAINS)}"
            while email in used_emails:
                email = f"{slug}{index:03d}{rng.randint(1, 99)}@{rng.choice(self.DOMAINS)}"
            used_emails.add(email)

            dien_thoai = "0" + rng.choice("35789") + "".join(
                str(rng.randint(0, 9)) for _ in range(8)
            )
            ngay_sinh = date(
                rng.randint(1988, 2004),
                rng.randint(1, 12),
                rng.randint(1, 28),
            )
            cac_ky_nang = rng.sample(SKILL_POOL, k=rng.randint(2, 5))
            cac_ung_vien.append(
                UngVien(
                    ho_ten=name,
                    email=email,
                    dien_thoai=dien_thoai,
                    ngay_sinh=ngay_sinh,
                    nguon=rng.choice(SOURCES),
                    cac_ky_nang=cac_ky_nang,
                    ghi_chu="Dữ liệu mẫu" if rng.random() < 0.1 else "",
                )
            )
        self._cac_ung_vien.them_nhieu(cac_ung_vien, he_thong=True)
        for ung_vien in cac_ung_vien:  # CV mẫu thật để nút "Mở CV" mở được khi trình diễn
            ung_vien.duong_dan_cv = f"cv/{ung_vien.id}.pdf"
            ghi_cv_mau(os.path.join(cau_hinh.THU_MUC_DU_LIEU, ung_vien.duong_dan_cv), ung_vien)
        self._cac_ung_vien._luu()
        self._nhat_ky.info("Sinh %d ứng viên (tuổi TB ~ %d)", count, 30)
        return cac_ung_vien

    # ------------------------------------------------------------------
    def _tao_cac_ho_so(
        self,
        rng: random.Random,
        cac_ung_vien: list[UngVien],
        cac_vi_tri: list[ViTri],
    ) -> list[HoSoUngTuyen]:
        cac_ho_so: list[HoSoUngTuyen] = []
        today = date.today()
        giai_doan_weights = [34, 26, 18, 12, 6, 4]
        da_tuyen: dict[str, int] = {}  # không sinh vượt số lượng cần tuyển của vị trí

        for index, ung_vien in enumerate(cac_ung_vien):
            so_of_cac_vi_tri = 2 if rng.random() < 0.2 else 1
            chosen = rng.sample(cac_vi_tri, k=min(so_of_cac_vi_tri, len(cac_vi_tri)))
            for vi_tri in chosen:
                muc_tieu_chi_so = rng.choices(
                    range(len(STAGES)), weights=giai_doan_weights, k=1
                )[0]
                if muc_tieu_chi_so == len(STAGES) - 1:
                    da_tuyen.setdefault(vi_tri.id, self._cac_ho_so.so_da_tuyen(vi_tri.id))
                    if da_tuyen[vi_tri.id] >= vi_tri.so_luong:
                        muc_tieu_chi_so -= 1  # dừng ở Offer
                    else:
                        da_tuyen[vi_tri.id] += 1
                da_ung_tuyen = today - timedelta(days=rng.randint(3, 70))
                trang_thai = "Đang xử lý"
                if muc_tieu_chi_so == len(STAGES) - 1:
                    trang_thai = "Đã tuyển"
                elif muc_tieu_chi_so >= 1 and rng.random() < 0.12:
                    trang_thai = "Bị loại"

                lich_su: list[BanGhiGiaiDoan] = []
                for chi_so_giai_doan in range(muc_tieu_chi_so + 1):
                    ban_ghi_ngay = da_ung_tuyen + timedelta(days=chi_so_giai_doan * 2)
                    if chi_so_giai_doan < muc_tieu_chi_so:
                        result = RESULT_PASS
                    elif trang_thai == "Bị loại":
                        result = RESULT_FAIL
                    elif trang_thai == "Đã tuyển":
                        result = RESULT_PASS
                    else:
                        result = RESULT_PASS if rng.random() < 0.55 else RESULT_PENDING
                    ghi_chu = ""
                    if result == RESULT_FAIL:
                        ghi_chu = "Chưa đáp ứng yêu cầu"
                    elif chi_so_giai_doan == 0:
                        ghi_chu = "Tiếp nhận hồ sơ"
                    lich_su.append(
                        BanGhiGiaiDoan(
                            giai_doan=STAGES[chi_so_giai_doan],
                            result=result,
                            when=ban_ghi_ngay,
                            ghi_chu=ghi_chu,
                        )
                    )

                ho_so = HoSoUngTuyen(
                    ung_vien_id=ung_vien.id,
                    vi_tri_id=vi_tri.id,
                    giai_doan=STAGES[muc_tieu_chi_so],
                    trang_thai=trang_thai,
                    lich_su=lich_su,
                    ngay_ung_tuyen=da_ung_tuyen,
                )
                cac_ho_so.append(ho_so)

        self._cac_ho_so.them_nhieu(cac_ho_so, he_thong=True)
        self._nhat_ky.info("Sinh %d hồ sơ ứng tuyển", len(cac_ho_so))
        return cac_ho_so

    # ------------------------------------------------------------------
    def _tao_cac_phong_van(
        self,
        rng: random.Random,
        cac_ho_so: list[HoSoUngTuyen],
    ) -> list:
        cac_phong_van = []
        now = datetime.now()
        # Người phỏng vấn = nhân viên phụ trách vị trí của hồ sơ (giống luồng đặt lịch thật).
        phu_trach = {vi_tri.id: vi_tri.nguoi_phu_trach for vi_tri in self._cac_vi_tri._cac_muc}
        ho_ten = {nv.ten_dang_nhap: nv.ten_hien_thi
                  for nv in (self._xac_thuc.cac_nguoi_dung() if self._xac_thuc else [])}

        for ho_so in cac_ho_so:
            chi_so_giai_doan = STAGES.index(ho_so.giai_doan)
            if chi_so_giai_doan < 2:
                continue
            if rng.random() < 0.25:
                continue

            rounds = STAGES[1: min(chi_so_giai_doan, 3) + 1]
            if ho_so.trang_thai == "Đã tuyển":
                rounds = STAGES[1:4]
            elif ho_so.trang_thai == "Bị loại":
                rounds = (ho_so.giai_doan,)

            for vong_chi_so, ten_vong in enumerate(rounds):
                if ten_vong not in STAGES[1:4]:
                    continue
                ten_dang_nhap = phu_trach.get(ho_so.vi_tri_id, "")
                nguoi_phong_van = ho_ten.get(ten_dang_nhap, "") or "Chưa phân công"
                # Vòng đã qua: trong quá khứ, theo thứ tự (Sàng lọc → PV1 → PV2).
                # Chỉ vòng hiện tại của hồ sơ đang xử lý mới có thể có lịch sắp tới.
                vong_hien_tai = ten_vong == ho_so.giai_doan and not ho_so.da_ket_thuc
                if vong_hien_tai:
                    offset_cac_ngay = rng.randint(-4, 12)
                else:
                    offset_cac_ngay = -30 + 8 * vong_chi_so + rng.randint(0, 4)
                moment = (now + timedelta(days=offset_cac_ngay)).replace(
                    hour=rng.randint(8, 17),
                    minute=rng.choice([0, 15, 30, 45]),
                    second=0,
                    microsecond=0,
                )
                chung = dict(
                    ho_so_id=ho_so.id,
                    ten_vong=ten_vong,
                    when=moment,
                    nguoi_phong_van=nguoi_phong_van,
                    trang_thai="Đã lên lịch",
                )
                if rng.random() < 0.5:
                    phong_van = PhongVanTrucTuyen(
                        link_hop=f"https://meet.example.com/{ho_so.id.lower()}-{vong_chi_so + 1}",
                        **chung,
                    )
                else:
                    phong_van = PhongVanNgoaiTuyen(
                        phong=f"Phòng {rng.randint(1, 5)}.{rng.randint(1, 9)}",
                        dia_chi="Tòa nhà ABC, 123 Nguyễn Trãi, TP.HCM",
                        **chung,
                    )

                da_qua = moment < now
                # Vòng cũ chắc chắn đã Đạt (hồ sơ đã qua vòng); vòng hiện tại chỉ có
                # đánh giá khi pipeline đã ghi kết quả, để hai bên khớp nhau.
                co_danh_gia = da_qua and (
                    not vong_hien_tai or ho_so.ket_qua_hien_tai == RESULT_PASS
                )
                if co_danh_gia:
                    result = RESULT_PASS
                    if ho_so.trang_thai == "Bị loại" and ten_vong == ho_so.giai_doan:
                        result = RESULT_FAIL
                    diem = round(rng.uniform(5.5, 9.5), 1)
                    phong_van.danh_gia = DanhGia(
                        phong_van_id=phong_van.id,
                        diem=diem,
                        binh_luan=rng.choice(
                            (
                                "Nền tảng tốt, giao tiếp rõ ràng.",
                                "Cần cải thiện kỹ năng chuyên môn.",
                                "Thái độ tích cực, phù hợp văn hóa công ty.",
                                "Trả lời tốt các câu hỏi tình huống.",
                            )
                        ),
                        result=result,
                        nguoi_danh_gia=nguoi_phong_van,
                    )
                    phong_van.trang_thai = "Đã hoàn thành"
                cac_phong_van.append(phong_van)

        if cac_phong_van:
            self._cac_phong_van.them_nhieu(cac_phong_van, he_thong=True)
            self._nhat_ky.info("Sinh %d lịch phỏng vấn", len(cac_phong_van))
        return cac_phong_van


def ghi_cv_mau(duong_dan: str, ung_vien: UngVien) -> None:
    """Ghi một CV mẫu dạng PDF một trang (tự dựng PDF, không cần thư viện ngoài)."""
    def chu(van_ban: str) -> str:  # phông chuẩn của PDF không có tiếng Việt: bỏ dấu
        return bo_dau(str(van_ban)).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    cac_dong = [
        "CURRICULUM VITAE",
        "",
        f"Ho ten: {ung_vien.ho_ten}",
        f"Email: {ung_vien.email}",
        f"Dien thoai: {ung_vien.dien_thoai}",
        f"Ngay sinh: {ung_vien.ngay_sinh.strftime('%d/%m/%Y') if ung_vien.ngay_sinh else ''}",
        f"Ky nang: {', '.join(sorted(ung_vien.cac_ky_nang))}",
        "",
        "(CV mau do he thong sinh ra de trinh dien)",
    ]
    noi_dung = "BT /F1 14 Tf 60 800 Td 24 TL " + " ".join(f"({chu(d)}) '" for d in cac_dong) + " ET"
    cac_doi_tuong = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        "/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        f"<< /Length {len(noi_dung)} >>\nstream\n{noi_dung}\nendstream",
    ]
    du_lieu = b"%PDF-1.4\n"
    vi_tri = []
    for so, doi_tuong in enumerate(cac_doi_tuong, 1):
        vi_tri.append(len(du_lieu))
        du_lieu += f"{so} 0 obj\n{doi_tuong}\nendobj\n".encode("latin-1")
    bang_xref = len(du_lieu)
    du_lieu += f"xref\n0 {len(cac_doi_tuong) + 1}\n0000000000 65535 f \n".encode("latin-1")
    du_lieu += "".join(f"{v:010d} 00000 n \n" for v in vi_tri).encode("latin-1")
    du_lieu += (f"trailer\n<< /Size {len(cac_doi_tuong) + 1} /Root 1 0 R >>\n"
                f"startxref\n{bang_xref}\n%%EOF\n").encode("latin-1")
    os.makedirs(os.path.dirname(duong_dan), exist_ok=True)
    with open(duong_dan, "wb") as tep:
        tep.write(du_lieu)
