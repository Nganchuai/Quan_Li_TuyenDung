"""Hằng số dùng chung: trạng thái, vai trò, regex, quyền, màu sắc.

Các giá trị cố định được khai báo bằng ``tuple`` để giữ nguyên thứ tự
(yêu cầu sử dụng kiểu dữ liệu tuple/set/dict của đề bài).
"""

from __future__ import annotations

# --------------------------------------------------------------------------
# Pipeline tuyển dụng
# --------------------------------------------------------------------------
STAGES: tuple[str, ...] = (
    "Ứng tuyển",
    "Sàng lọc hồ sơ",
    "Phỏng vấn vòng 1",
    "Phỏng vấn vòng 2",
    "Offer",
    "Đã tuyển",
)

INTERVIEW_ROUNDS: tuple[str, ...] = STAGES[1:4]  # Sàng lọc, PV vòng 1, PV vòng 2

TERMINAL_STATUS: tuple[str, ...] = ("Đã tuyển", "Bị loại", "Rút hồ sơ")
APPLICATION_STATUS: tuple[str, ...] = (
    "Đang xử lý",
    "Đã tuyển",
    "Bị loại",
    "Rút hồ sơ",
)

RESULT_PASS = "Đạt"
RESULT_FAIL = "Không đạt"
RESULT_PENDING = "Chưa có"
RESULTS: tuple[str, ...] = (RESULT_PASS, RESULT_FAIL, RESULT_PENDING)

STAGE_COLORS: dict[str, str] = {
    "Ứng tuyển": "#5D6D7E",
    "Sàng lọc hồ sơ": "#2E86C1",
    "Phỏng vấn vòng 1": "#2874A6",
    "Phỏng vấn vòng 2": "#1F618D",
    "Offer": "#B9770E",
    "Đã tuyển": "#1E8449",
    "Bị loại": "#C0392B",
    "Rút hồ sơ": "#7F8C8D",
}

CAC_MAU_KET_QUA: dict[str, str] = {
    RESULT_PASS: "#1E8449",
    RESULT_FAIL: "#C0392B",
    RESULT_PENDING: "#7F8C8D",
}

# --------------------------------------------------------------------------
# Vị trí tuyển dụng
# --------------------------------------------------------------------------
POSITION_STATUS: tuple[str, ...] = ("Đang tuyển", "Tạm dừng", "Đã đóng")
POSITION_STATUS_OPEN = POSITION_STATUS[0]

DEPARTMENTS: tuple[str, ...] = (
    "Công nghệ",
    "Kinh doanh",
    "Marketing",
    "Nhân sự",
    "Kế toán",
    "Chăm sóc khách hàng",
    "Khác",
)

# --------------------------------------------------------------------------
# Ứng viên
# --------------------------------------------------------------------------
SOURCES: tuple[str, ...] = (
    "LinkedIn",
    "Facebook",
    "TopCV",
    "Giới thiệu",
    "Website công ty",
    "Cổng ứng tuyển",
    "Khác",
)
SOURCE_PORTAL = SOURCES[5]  # hồ sơ do chính ứng viên nộp qua cổng công khai

SKILL_POOL: tuple[str, ...] = (
    "Python", "OOP", "SQL", "Git", "Django", "Flask", "FastAPI", "Tkinter",
    "Pandas", "Numpy", "Machine Learning", "HTML", "CSS", "JavaScript",
    "React", "Java", "C#", ".NET", "Excel", "Power BI", "Giao tiếp",
    "Tiếng Anh", "Quản lý dự án", "SEO", "Facebook Ads",
)

# --------------------------------------------------------------------------
# Tài khoản & phân quyền
# --------------------------------------------------------------------------
ROLES: tuple[str, ...] = ("admin", "recruiter")
ROLE_LABELS: dict[str, str] = {"admin": "Quản trị viên", "recruiter": "Nhân viên tuyển dụng"}

PERMISSION_POSITION_CREATE = "position.create"
PERMISSION_POSITION_EDIT = "position.edit"
PERMISSION_POSITION_DELETE = "position.delete"
PERMISSION_CANDIDATE_CREATE = "candidate.create"
PERMISSION_CANDIDATE_EDIT = "candidate.edit"
PERMISSION_CANDIDATE_DELETE = "candidate.delete"
PERMISSION_APPLICATION_CREATE = "application.create"
PERMISSION_APPLICATION_ADVANCE = "application.advance"
PERMISSION_APPLICATION_REJECT = "application.reject"
PERMISSION_APPLICATION_REOPEN = "application.reopen"
PERMISSION_APPLICATION_DELETE = "application.delete"
PERMISSION_INTERVIEW_MANAGE = "interview.manage"
PERMISSION_EVALUATION_MANAGE = "evaluation.manage"
QUYEN_XUAT_BAO_CAO = "report.export"
QUYEN_XEM_THONG_KE = "stats.view"
PERMISSION_SAMPLE_GENERATE = "sample.generate"
QUYEN_NHAP_CONG_VIEC = "job.import"
QUYEN_QUAN_LI_SAO_LUU = "backup.manage"
PERMISSION_USER_MANAGE = "user.manage"

# Xem toàn bộ dữ liệu; thiếu quyền này thì chỉ thấy vị trí được giao và hồ sơ thuộc vị trí đó.
QUYEN_XEM_TAT_CA = "data.view_all"

# Nhân viên tuyển dụng: xử lý hồ sơ trong phạm vi các vị trí được giao.
RECRUITER_PERMISSIONS: frozenset[str] = frozenset({
    PERMISSION_CANDIDATE_CREATE,
    PERMISSION_CANDIDATE_EDIT,
    PERMISSION_CANDIDATE_DELETE,
    PERMISSION_APPLICATION_CREATE,
    PERMISSION_APPLICATION_ADVANCE,
    PERMISSION_APPLICATION_REJECT,
    PERMISSION_APPLICATION_DELETE,
    PERMISSION_INTERVIEW_MANAGE,
    PERMISSION_EVALUATION_MANAGE,
    QUYEN_XUAT_BAO_CAO,
    QUYEN_XEM_THONG_KE,
})

# Quản trị viên (giám đốc): lập yêu cầu tuyển dụng, giao việc, giám sát toàn bộ,
# quản lý tài khoản/dữ liệu. Không trực tiếp chuyển vòng, phỏng vấn hay đánh giá.
ADMIN_PERMISSIONS: frozenset[str] = frozenset({
    PERMISSION_POSITION_CREATE,
    PERMISSION_POSITION_EDIT,
    PERMISSION_POSITION_DELETE,
    PERMISSION_CANDIDATE_CREATE,
    PERMISSION_CANDIDATE_EDIT,
    PERMISSION_CANDIDATE_DELETE,
    PERMISSION_APPLICATION_CREATE,
    PERMISSION_APPLICATION_REOPEN,
    PERMISSION_APPLICATION_DELETE,
    QUYEN_XUAT_BAO_CAO,
    QUYEN_XEM_THONG_KE,
    PERMISSION_SAMPLE_GENERATE,
    QUYEN_NHAP_CONG_VIEC,
    QUYEN_QUAN_LI_SAO_LUU,
    PERMISSION_USER_MANAGE,
    QUYEN_XEM_TAT_CA,
})

DEFAULT_ADMIN_USERNAME = "admin"
DEMO_PASSWORD = "Demo@12345"  # chỉ dùng cho tài khoản mẫu, ghi rõ trong README
# Nhân viên tuyển dụng mẫu: (tên đăng nhập, họ tên). Họ tên cũng là tên người phỏng vấn.
NHAN_VIEN_MAU = (
    ("hr01", "Lưu Trọng Ngân"),
    ("hr02", "Hồ Minh Chiến"),
    ("hr03", "Nguyễn Thế Bảo"),
)

# --------------------------------------------------------------------------
# Lịch phỏng vấn
# --------------------------------------------------------------------------
INTERVIEW_TYPE_ONLINE = "online"
INTERVIEW_TYPE_OFFLINE = "offline"
INTERVIEW_TYPES: tuple[str, ...] = (INTERVIEW_TYPE_ONLINE, INTERVIEW_TYPE_OFFLINE)
INTERVIEW_TYPE_LABELS: dict[str, str] = {"online": "Trực tuyến", "offline": "Tại văn phòng"}

INTERVIEW_STATUS: tuple[str, ...] = ("Đã lên lịch", "Đã hoàn thành", "Đã hủy")
INTERVIEW_STATUS_SCHEDULED = INTERVIEW_STATUS[0]
INTERVIEW_STATUS_DONE = INTERVIEW_STATUS[1]
INTERVIEW_STATUS_CANCELLED = INTERVIEW_STATUS[2]

# --------------------------------------------------------------------------
# Định dạng & regex
# --------------------------------------------------------------------------
DATE_FORMAT_DISPLAY = "%d/%m/%Y"
DATETIME_FORMAT_ISO = "%Y-%m-%dT%H:%M:%S"
DINH_DANG_NGAY_ISO = "%Y-%m-%d"

EMAIL_PATTERN = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
PHONE_PATTERN = r"^(0|\+84)(3|5|7|8|9)\d{8}$"
DATE_PATTERN = r"^(0[1-9]|[12]\d|3[01])/(0[1-9]|1[0-2])/\d{4}$"
ENTITY_ID_PATTERN = r"^(POS|CAN|APP|INT)\d{3,}$"
USERNAME_PATTERN = r"^[a-zA-Z0-9_]{4,20}$"
PASSWORD_PATTERN = r"^(?=.*[A-Za-z])(?=.*\d).{8,}$"
FULLNAME_PATTERN = r"^[^\W\d_]+(?:[ '\-][^\W\d_]+)*$"

MIN_AGE = 16
MAX_AGE = 65
MIN_SCORE = 1.0
MAX_SCORE = 10.0

# --------------------------------------------------------------------------
# File / CSV
# --------------------------------------------------------------------------
CSV_ENCODING = "utf-8-sig"
JSON_ENCODING = "utf-8"

# --------------------------------------------------------------------------
# Nhãn menu (dùng lại ở nhiều nơi)
# --------------------------------------------------------------------------
CAC_TAB_UNG_DUNG: tuple[str, ...] = (
    "Vị trí",
    "Ứng viên",
    "Pipeline",
    "Phỏng vấn",
    "Thống kê",
    "Quản trị",
)
