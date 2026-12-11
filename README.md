# RecruitHub – Hệ thống Quản lý Tuyển dụng

> Bài tập học phần **Lập trình Python** – Đề tài 23. Ứng dụng desktop viết bằng **Python + Tkinter / customtkinter**,
> lưu dữ liệu bằng **JSON** (không dùng cơ sở dữ liệu).

- Kiến trúc phân lớp `ui/` → `managers/` → `storage/`, nối với nhau qua `ngu_canh.py`.
- Đăng nhập, phân quyền **Quản trị viên / Nhân viên tuyển dụng**; mỗi nhân viên chỉ thấy các vị trí được giao.
- Pipeline 6 giai đoạn, lịch phỏng vấn đúng vòng và chống trùng giờ, thống kê funnel vẽ bằng Canvas.
- Lưu CV ứng viên, xuất báo cáo CSV/JSON/TXT, sao lưu – khôi phục, lấy việc làm từ API công khai.
- 51 bài kiểm thử tự động cho tầng nghiệp vụ.

📘 Hướng dẫn thao tác chi tiết từng màn hình: **[HUONG_DAN_SU_DUNG.md](HUONG_DAN_SU_DUNG.md)**

## Mục lục

1. [Thành viên và phân công](#1-thành-viên-và-phân-công)
2. [Chức năng chính](#2-chức-năng-chính)
3. [Cài đặt và chạy](#3-cài-đặt-và-chạy)
4. [Tài khoản và phân quyền](#4-tài-khoản-và-phân-quyền)
5. [Tóm tắt cách sử dụng](#5-tóm-tắt-cách-sử-dụng)
6. [Dữ liệu](#6-dữ-liệu)
7. [Lấy việc làm từ API](#7-lấy-việc-làm-từ-api)
8. [Cấu trúc mã nguồn](#8-cấu-trúc-mã-nguồn)
9. [Xử lý sự cố](#9-xử-lý-sự-cố)

---

## 1. Thành viên và phân công

| STT | Họ và tên | MSSV | Vai trò | Tài khoản GitHub |
|:---:|-----------|------|---------|------------------|
| 1 | Lưu Trọng Ngân | 2001240290 | Nhóm trưởng | Nganchuai |
| 2 | Hồ Minh Chiến | 2001240051 | Thành viên | Minh Chien |
| 3 | Nguyễn Thế Bảo | 2044240029 | Thành viên | nguyenthebaoa7pbc2021-coder |

Nhóm chia việc **theo chức năng**: mỗi người làm trọn một nhóm chức năng (lớp dữ liệu → xử lý nghiệp vụ → giao diện).
Nhóm trưởng xây **nền tảng chung** và **luồng tuyển dụng cốt lõi**; phần **giao diện chia đều** cho 3 người.
Giải thích mã nguồn theo từng người: `bao_cao/GIAI_THICH_CODE_THEO_THANH_VIEN.docx`.

| Thành viên | Vai trò | Đóng góp |
|---|---|:---:|
| Lưu Trọng Ngân | Nhóm trưởng – nền tảng hệ thống và các chức năng cốt lõi | **45%** |
| Hồ Minh Chiến | Lập trình các chức năng nghiệp vụ | **33%** |
| Nguyễn Thế Bảo | Thống kê, báo cáo, tiện ích và kiểm thử | **22%** |

**Phần xử lý (không giao diện)**

| Thành viên | Chức năng | File chính |
|---|---|---|
| **Lưu Trọng Ngân** | **Kiến trúc & nền tảng:** chia lớp models → managers → storage, cấu hình, hằng số, khởi động | `main.py`, `ngu_canh.py`, `cau_hinh.py`, `hang_so.py` |
| | **Lớp cơ sở dùng chung:** thực thể gốc (ABC), CRUD chung, kiểm tra quyền, ngoại lệ | `models/thuc_the_co_so.py`, `managers/quan_li_co_so.py`, `utils/ngoai_le.py` |
| | **Lưu trữ JSON an toàn** | `storage/kho_du_lieu_json.py` |
| | **Đăng nhập, phân quyền 2 vai trò, phạm vi dữ liệu**, băm mật khẩu, khóa sau 5 lần sai | `models/nguoi_dung.py`, `managers/quan_li_xac_thuc.py`, `utils/bao_mat.py` |
| | **Pipeline tuyển dụng:** 6 giai đoạn, chuyển vòng khi Đạt, loại, mở lại, xóa hồ sơ, không tuyển vượt số lượng | `models/ho_so_ung_tuyen.py`, `managers/quan_li_ho_so.py` |
| **Hồ Minh Chiến** | **Quản lý vị trí:** thêm/sửa/xóa, giao nhân viên phụ trách, tự đóng khi hết hạn | `models/vi_tri.py`, `managers/quan_li_vi_tri.py` |
| | **Quản lý ứng viên:** thêm/sửa/xóa, tìm kiếm, chống trùng, **regex email và số điện thoại**, lưu CV | `models/ung_vien.py`, `managers/quan_li_ung_vien.py`, `utils/kiem_tra_du_lieu.py` |
| | **Phỏng vấn & đánh giá:** đặt/dời/hủy lịch đúng vòng, người phỏng vấn là nhân viên phụ trách, chống trùng giờ, chấm điểm | `models/phong_van.py`, `models/danh_gia.py`, `managers/quan_li_phong_van.py` |
| | **Cổng ứng tuyển:** ứng viên tự nộp hồ sơ | `services/cong_ung_tuyen.py`, `apply.py` |
| **Nguyễn Thế Bảo** | **Thống kê:** funnel, nguồn ứng viên, tỷ lệ đạt, tiến độ theo nhân viên | `managers/quan_li_thong_ke.py` |
| | **Xuất báo cáo** CSV / JSON / TXT | `services/dich_vu_bao_cao.py` |
| | **Sao lưu – khôi phục, nhật ký hoạt động, thông tin hệ thống** | `storage/dich_vu_sao_luu.py`, `utils/nhat_ky.py`, `utils/thong_tin_he_thong.py` |
| | **Dữ liệu mẫu, lấy việc làm từ API** | `services/tao_du_lieu_mau.py`, `services/dich_vu_nhap_cong_viec.py` |
| | **Kiểm thử (51 bài) và tài liệu** | `kiem_thu.py`, `README.md`, `HUONG_DAN_SU_DUNG.md` |

**Phần giao diện (chia đều)**

| Thành viên | Màn hình | Yêu cầu đề tài đáp ứng |
|---|---|---|
| **Lưu Trọng Ngân** | Cửa sổ chính (thanh bên, menu, thanh trạng thái), màn hình đăng nhập, **tab Pipeline**, **thẻ ứng viên** | **Treeview pipeline**, **Custom CandidateCard** |
| **Hồ Minh Chiến** | Tab Vị trí, tab Ứng viên, **tab Phỏng vấn**, ô nhập có nhãn / chọn ngày | **DateEntry** (tkcalendar) |
| **Nguyễn Thế Bảo** | **Tab Thống kê** và biểu đồ Canvas, tab Quản trị, cổng ứng tuyển, hộp thoại nhập việc làm, chủ đề màu và bảng dùng chung | **Canvas funnel chart** |

**Báo cáo và trình bày**

| Thành viên | Phần báo cáo | Khi demo |
|---|---|---|
| **Lưu Trọng Ngân** | Mở đầu, Chương 1, mục 2.1, 2.3; ghép báo cáo | Kiến trúc; luồng đăng nhập → phân quyền → tạo vị trí, giao việc → xử lý hồ sơ trên Pipeline |
| **Hồ Minh Chiến** | Mục 2.2, 2.4 | Vị trí, ứng viên (kèm CV), đặt lịch và đánh giá phỏng vấn |
| **Nguyễn Thế Bảo** | Mục 2.5, 2.6, Chương 3, Phụ lục | Thống kê, xuất báo cáo, sao lưu, lấy việc làm từ API, chạy kiểm thử |

---

## 2. Chức năng chính

| Mã | Chức năng |
|---|---|
| F01 | Quản lý vị trí tuyển dụng: kỹ năng yêu cầu, lương, hạn nộp, **nhân viên phụ trách** |
| F02 | Tiếp nhận ứng viên và tạo hồ sơ ứng tuyển; đính kèm và mở **CV (PDF/Word)** |
| F03 | Sửa / xóa ứng viên (nhân viên chỉ xóa trong phạm vi vị trí mình phụ trách) |
| F04 | Pipeline dạng cây theo 6 giai đoạn: chuyển vòng, loại, xóa, mở lại hồ sơ |
| F05 | Đặt / dời / hủy lịch phỏng vấn đúng vòng hiện tại, trực tuyến hoặc tại văn phòng, chống trùng giờ |
| F06 | Nhập điểm 1–10, nhận xét, Đạt / Không đạt → tự cập nhật hồ sơ |
| F07 | Tìm kiếm gần đúng (bỏ dấu tiếng Việt), lọc kết hợp, sắp xếp theo cột |
| F08 | Thống kê funnel và tỷ lệ chuyển đổi bằng Canvas; tiến độ theo từng nhân viên |
| F09 | Thống kê nguồn ứng viên và tỷ lệ đạt |
| F10 | Xuất báo cáo CSV (ứng viên, pipeline), JSON và TXT tổng hợp |
| F11 | Sinh dữ liệu mẫu bằng `random` (chỉ Quản trị viên) |
| F12 | Lấy việc làm từ API (Remotive; Jobicy khi tìm theo từ khóa) hoặc dữ liệu offline |
| F13 | Đăng nhập, đổi mật khẩu, quản lý tài khoản (tài khoản do Quản trị viên cấp) |
| F14 | Sao lưu / khôi phục dữ liệu JSON và thư mục CV |
| F15 | Ghi nhật ký hoạt động vào `data/logs/activity.log` |
| F16 | Cổng ứng tuyển công khai: ứng viên tự nộp hồ sơ, hồ sơ vào thẳng pipeline của nhân viên phụ trách |

---

## 3. Cài đặt và chạy

**Yêu cầu:** Python **3.10 trở lên** (đã chạy thử với 3.11), Tkinter (có sẵn khi cài Python trên Windows).
Thư viện ngoài trong `requirements.txt`: `customtkinter` (giao diện), `tkcalendar` (ô chọn ngày), `requests` (gọi API).

```bash
cd recruitment_app
python -m pip install -r requirements.txt
python main.py          # ứng dụng cho Quản trị viên / Nhân viên tuyển dụng
python apply.py         # cổng ứng tuyển cho người ứng tuyển (không cần đăng nhập)
python kiem_thu.py      # chạy 51 bài kiểm thử
```

Tùy chọn dòng lệnh của `main.py`:

| Tham số | Ý nghĩa |
|---|---|
| `--help`, `--version` | Xem hướng dẫn / phiên bản |
| `--data-dir "D:/du_lieu"` | Dùng thư mục dữ liệu khác (backup, exports, logs, cv cũng nằm trong đó) |
| `--reset-sample` | Sau khi đăng nhập Quản trị viên, sinh lại dữ liệu mẫu |

Thiếu `tkcalendar` thì ô chọn ngày tự chuyển sang nhập `dd/mm/yyyy`; thiếu `requests` thì chức năng API
gợi ý dùng dữ liệu offline.

---

## 4. Tài khoản và phân quyền

> **Bản nộp kèm sẵn dữ liệu mẫu** trong `data/` (7 vị trí, 20 ứng viên, 22 hồ sơ, 19 lịch phỏng vấn, CV mẫu),
> mở ứng dụng là có dữ liệu để xem ngay.

### Quản trị viên

Lần chạy đầu, ứng dụng tự tạo tài khoản **`admin`** với **mật khẩu ngẫu nhiên** ghi trong `data/FIRST_RUN_ADMIN.txt`
(không hard-code trong mã nguồn). Đăng nhập, đổi mật khẩu khi được nhắc, rồi **xóa file** đó.
Muốn thử lại luồng lần chạy đầu: xóa thư mục `data/` rồi chạy lại.

### Nhân viên tuyển dụng (tài khoản demo)

| Tên đăng nhập | Mật khẩu | Họ tên | Vị trí phụ trách trong dữ liệu mẫu |
|---|---|---|---|
| `hr01` | `Demo@12345` | Lưu Trọng Ngân | POS005, POS006, POS007 |
| `hr02` | `Demo@12345` | Hồ Minh Chiến | POS003, POS004 |
| `hr03` | `Demo@12345` | Nguyễn Thế Bảo | POS001, POS002 |

Họ tên nhân viên cũng là **tên người phỏng vấn** trên lịch. *Dữ liệu → Sinh dữ liệu mẫu* tạo lại 3 tài khoản
này nếu chưa có. Mật khẩu demo chỉ để trình diễn; khi dùng thật hãy đổi hoặc xóa tài khoản demo.

### Phân quyền

| Chức năng | Quản trị viên | Nhân viên tuyển dụng |
|---|:---:|:---:|
| Phạm vi dữ liệu được xem | Toàn hệ thống | Vị trí được giao + hồ sơ, ứng viên, lịch PV thuộc vị trí đó |
| Tạo / sửa / xóa vị trí, giao nhân viên phụ trách | ✔ | – |
| Thêm / sửa ứng viên, tạo hồ sơ, đính kèm CV | ✔ | ✔ (vị trí của mình) |
| Chuyển vòng, loại ứng viên, đặt lịch và đánh giá phỏng vấn | – | ✔ (vị trí của mình) |
| Xóa hồ sơ, xóa ứng viên (trừ người đã tuyển) | ✔ | ✔ (vị trí của mình) |
| Thống kê và xuất báo cáo | ✔ toàn hệ thống | ✔ phần việc của mình |
| Mở lại hồ sơ đã kết thúc | ✔ | – |
| Quản lý tài khoản, sao lưu / khôi phục, sinh dữ liệu mẫu, lấy việc từ API | ✔ | – |

- Không có tự đăng ký: tài khoản do Quản trị viên tạo ở tab **Quản trị**.
- Quyền được kiểm tra ở **cả giao diện và tầng nghiệp vụ** (`QuanLiCoSo._yeu_cau`, phạm vi dữ liệu ở
  `QuanLiCoSo.items` / `kiem_tra_pham_vi`), nên gọi hàm trực tiếp cũng không vượt quyền được.
- Đăng nhập sai **5 lần** thì tài khoản bị khóa tạm **120 giây**.

---

## 5. Tóm tắt cách sử dụng

Quy trình một hồ sơ (không được nhảy cóc):
`Ứng tuyển → Sàng lọc hồ sơ → Phỏng vấn vòng 1 → Phỏng vấn vòng 2 → Offer → Đã tuyển`

| Màn hình | Làm gì |
|---|---|
| **Tab Vị trí** | Admin thêm/sửa vị trí, chọn **nhân viên phụ trách**; tìm kiếm, lọc phòng ban, chỉ hiện vị trí đang tuyển |
| **Tab Ứng viên** | Nhập ứng viên, chọn vị trí ứng tuyển; **Chọn file…** đính kèm CV, **Mở CV** để xem; xem dạng Bảng hoặc Thẻ |
| **Tab Pipeline** | Cây hồ sơ theo giai đoạn: Đánh giá Đạt/Không đạt, Chuyển vòng, Loại, Đặt lịch PV, Xóa hồ sơ, **Mở CV ứng viên**, Mở lại (admin) |
| **Tab Phỏng vấn** | Chọn hồ sơ → vòng tự nhảy về vòng hiện tại, người phỏng vấn tự điền; đặt / dời / hủy lịch; nhập điểm và kết quả |
| **Tab Thống kê** | Funnel, tỷ lệ chuyển đổi, nguồn ứng viên; admin có thêm bảng tiến độ từng nhân viên; nút xuất báo cáo |
| **Tab Quản trị** | Tài khoản, sao lưu / khôi phục, nhật ký hoạt động (chỉ admin) |
| **Cổng ứng tuyển** | `python apply.py` hoặc nút ở màn hình đăng nhập: ứng viên chọn vị trí, điền thông tin, đính kèm CV, gửi hồ sơ |

Phím tắt: `F5` làm mới dữ liệu, `Ctrl+F` tìm kiếm, `Ctrl+Q` thoát, nhấp đúp để xem chi tiết.
Các bước chi tiết cho từng nút bấm: xem **[HUONG_DAN_SU_DUNG.md](HUONG_DAN_SU_DUNG.md)**.

---

## 6. Dữ liệu

Toàn bộ dữ liệu nằm trong `data/`. Mỗi file JSON là một danh sách bản ghi, liên kết với nhau bằng mã
(`candidate_id`, `position_id`, `application_id`, `recruiter`).

| File / thư mục | Nội dung |
|---|---|
| `users.json` | Tài khoản (mật khẩu băm PBKDF2 + salt, không lưu mật khẩu thật) |
| `positions.json` | Vị trí tuyển dụng, kèm `recruiter` – nhân viên phụ trách |
| `candidates.json` | Ứng viên, kèm `cv_path` (đường dẫn tương đối tới CV) |
| `applications.json` | Hồ sơ ứng tuyển + lịch sử từng vòng |
| `interviews.json` | Lịch phỏng vấn + đánh giá |
| `crawled_jobs.json` / `crawled_jobs_offline.json` | Tin việc làm lấy từ API / dữ liệu offline dự phòng |
| `cv/` | CV ứng viên (PDF/DOC/DOCX ≤ 5 MB), đặt tên theo mã: `CAN001.pdf` |
| `backup/` | Bản sao lưu `.zip` (JSON + CV) |
| `exports/` | Báo cáo xuất ra (CSV / JSON / TXT) |
| `logs/` | Nhật ký hoạt động `activity.log` |

`KhoDuLieuJson` ghi an toàn: chép file cũ thành `.bak`, ghi ra `.tmp` rồi `os.replace`. JSON sai định dạng thì
ứng dụng báo lỗi kèm gợi ý khôi phục từ `.bak` hoặc bản sao lưu.

> ⚠️ Không đưa thư mục `data/` lên GitHub (chứa mật khẩu đã băm, `FIRST_RUN_ADMIN.txt` và dữ liệu cá nhân):
> thêm `data/`, `__pycache__/`, `*.pyc` vào `.gitignore`.

---

## 7. Lấy việc làm từ API

Menu **Công cụ → Lấy việc làm từ API/Crawl…** (chỉ Quản trị viên):

1. Nhập từ khóa, số tin, bấm **Lấy từ API**.
   - Không nhập từ khóa → **Remotive** (`https://remotive.com/api/remote-jobs`).
   - Có từ khóa → **Jobicy** (`https://jobicy.com/api/jobs?tag=...`), vì Remotive hiện bỏ qua tham số tìm kiếm.
2. Không có mạng → bấm **Dùng dữ liệu offline**.
3. Chọn một hoặc nhiều tin, xem chi tiết, bấm **Nhập thành vị trí**; sau đó giao vị trí cho nhân viên ở tab Vị trí.

Lỗi mạng / quá thời gian đều có thông báo tiếng Việt. Tiêu đề trùng với vị trí đang tuyển được bỏ qua.

---

## 8. Cấu trúc mã nguồn

```
recruitment_app/
├── main.py              # điểm vào, tham số dòng lệnh, vòng lặp đăng nhập
├── apply.py             # cổng ứng tuyển chạy độc lập (không cần đăng nhập)
├── cau_hinh.py          # đường dẫn, font, màu, kích thước
├── hang_so.py           # giai đoạn, quyền, regex, tài khoản mẫu
├── ngu_canh.py          # NguCanhUngDung: tạo và nối các manager / service
├── kiem_thu.py          # 51 bài kiểm thử (unittest)
├── models/              # ThucTheCoSo (ABC), ViTri, UngVien, HoSoUngTuyen,
│                        # PhongVan (TrucTuyen / NgoaiTuyen), DanhGia, NguoiDung
├── managers/            # QuanLiCoSo + 6 manager nghiệp vụ
├── storage/             # KhoDuLieuJson, DichVuSaoLuu
├── services/            # CongUngTuyen, DichVuBaoCao, TaoDuLieuMau, DichVuNhapCongViec
├── ui/                  # cửa sổ đăng nhập, cửa sổ chính, 6 tab, cổng ứng tuyển, hộp thoại API
│   └── widgets/         # TheUngVien, BieuDoPhieu, BangDuLieu, ô nhập có nhãn
├── utils/               # kiểm tra dữ liệu (regex), bảo mật, nhật ký, ngoại lệ, thông tin hệ thống
├── data/                # dữ liệu chương trình (mục 6)
└── docs/                # tài liệu kèm theo (báo cáo Word nằm ở ../bao_cao/)
```

### Điểm kỹ thuật nổi bật

- **OOP:** `ThucTheCoSo(ABC)`; `PhongVan` → `PhongVanTrucTuyen` / `PhongVanNgoaiTuyen`;
  `NguoiDung(ABC)` → `NguoiDungQuanTri` / `NguoiDungTuyenDung` ghi đè `cac_quyen()` (đa hình).
- **Kiểu dữ liệu:** `tuple` cho giai đoạn, `set` cho kỹ năng, `dict` cho JSON, `list` cho bản ghi.
- **Regex:** email, số điện thoại Việt Nam, ngày `dd/mm/yyyy`, mã `POS/CAN/APP/INT`, tên đăng nhập.
- **Ngoại lệ tự định nghĩa:** `LoiKiemTra`, `LoiTrungLap`, `LoiKhongTimThay`, `TuChoiQuyen`, `LoiNghiepVu`, `LoiLuuTru`.
- **Ghi JSON an toàn:** `.bak` → `.tmp` → `os.replace`.
- **Module `sys`:** `sys.argv` (tham số dòng lệnh), `utils/thong_tin_he_thong.py`, `sys.frozen` khi đóng gói.
- **Widget nâng cao:** Treeview, DateEntry (tkcalendar), Canvas (funnel / cột), Menu, thẻ `TheUngVien` tự xây dựng.
- **Giao diện mượt:** chuyển tab chỉ nạp lại dữ liệu khi có thay đổi (`KhoDuLieuJson.so_lan_ghi`); thẻ ứng viên
  chỉ dựng khi xem dạng Thẻ.

---

## 9. Xử lý sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| Không mở được file JSON | Khôi phục từ `data/backup/` hoặc file `.bak` tương ứng trong `data/` |
| Quên mật khẩu admin | Dùng tài khoản admin khác; nếu chỉ còn một admin, khôi phục bản sao lưu trước đó |
| Nhân viên đăng nhập không thấy dữ liệu | Admin chưa giao vị trí: tab Vị trí → chọn vị trí → ô *Nhân viên phụ trách* → **Sửa** |
| Không đặt được lịch phỏng vấn | Hồ sơ phải ở vòng phỏng vấn (từ *Sàng lọc hồ sơ*) và vị trí đã có người phụ trách |
| Bấm **Mở CV** báo chưa có CV / thiếu tệp | Chọn lại tệp bằng **Chọn file…** ở tab Ứng viên rồi bấm **Sửa** |
| Không cài được `tkcalendar` | Ứng dụng tự dùng ô nhập ngày `dd/mm/yyyy` |
| API lỗi / không có mạng | Dùng nút **Dùng dữ liệu offline** trong hộp thoại lấy việc làm |
| Nút **Gửi hồ sơ** ở cổng ứng tuyển bị mờ | Chọn vị trí đang tuyển, điền đủ thông tin và tick xác nhận |
| Hồ sơ mới nộp chưa thấy trong app đang mở | Bấm **F5** để đọc lại dữ liệu từ đĩa |
| Giao diện bị thu nhỏ trên Windows | Chỉnh *Settings → Display → Scale* hoặc dùng độ phân giải ≥ 1280×720 |
| Lỗi không mong muốn | Xem chi tiết trong `data/logs/activity.log` |
