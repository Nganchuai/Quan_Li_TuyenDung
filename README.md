
## 1. Thành viên nhóm

| STT | Họ và tên | MSSV | Vai trò | Tài khoản GitHub |
|:---:|-----------|------|---------|------------------|
| 1 | Lưu Trọng Ngân | 2001240290 | Nhóm trưởng | Nganchuai |
| 2 | Nguyễn Thế Bảo | 2044240029 | Thành viên | nguyenthebaoa7pbc2021-coder |
| 3 | Hồ Minh Chiến | 2001240051 | Thành Viên | Minh Chien    |


# Hệ thống Quản lý Tuyển dụng

Ứng dụng desktop viết bằng **Python + Tkinter**, lưu dữ liệu bằng **JSON** (không dùng
cơ sở dữ liệu), phục vụ bài tập học phần Lập trình Python – Đề tài 23.

- Kiến trúc phân lớp: `ui/` → `managers/` → `storage/`, dùng chung qua `ngu_canh.py`.
- Có đăng nhập, phân quyền **Quản trị viên / Nhân viên tuyển dụng**.
- Pipeline 6 giai đoạn, lịch phỏng vấn có chống trùng, thống kê funnel bằng Canvas.
- Xuất báo cáo CSV/JSON/TXT, sao lưu – khôi phục, lấy việc làm từ API công khai.

---


## 1. Chức năng chính

| Mã | Chức năng |
|---|---|
| F01 | Quản lý vị trí tuyển dụng, yêu cầu kỹ năng, lương, hạn nộp |
| F02 | Tiếp nhận hồ sơ ứng viên và tạo hồ sơ ứng tuyển |
| F03 | Xem/sửa/xóa ứng viên (xóa chỉ dành cho Quản trị viên) |
| F04 | Pipeline dạng cây theo 6 giai đoạn, chuyển vòng / loại ứng viên |
| F05 | Đặt lịch phỏng vấn trực tuyến hoặc tại văn phòng, chống trùng lịch |
| F06 | Nhập điểm 1–10, nhận xét, Đạt/Không đạt → tự cập nhật hồ sơ |
| F07 | Tìm kiếm gần đúng (bỏ dấu tiếng Việt), lọc kết hợp, sắp xếp theo cột |
| F08 | Thống kê funnel và tỷ lệ chuyển đổi bằng Canvas |
| F09 | Thống kê nguồn ứng viên và tỷ lệ đạt |
| F10 | Xuất báo cáo CSV (ứng viên, pipeline), JSON và TXT tổng hợp |
| F11 | Sinh dữ liệu mẫu bằng `random` (chỉ Quản trị viên) |
| F12 | Lấy việc làm từ API Remotive hoặc dùng dữ liệu offline |
| F13 | Đăng ký, đăng nhập, đổi mật khẩu, quản lý tài khoản |
| F14 | Sao lưu / khôi phục toàn bộ thư mục dữ liệu |
| F15 | Ghi nhật ký hoạt động vào `data/logs/activity.log` |
| F16 | Cổng ứng tuyển công khai: ứng viên tự nộp hồ sơ, bắt buộc đủ họ tên / email / SĐT / ngày sinh, hồ sơ vào thẳng pipeline |

---

## 2. Yêu cầu hệ thống

- Python **3.10 trở lên** (đã chạy thử với Python 3.11).
- Tkinter (thường đi kèm Python trên Windows).
- Thư viện ngoài: `tkcalendar`, `requests` (xem `requirements.txt`).
- Nếu chưa cài `tkcalendar`, ứng dụng vẫn chạy: ô chọn ngày tự chuyển sang nhập tay
  theo dạng `dd/mm/yyyy`. Nếu chưa cài `requests`, chức năng API sẽ gợi ý dùng dữ liệu offline.

---

## 3. Cài đặt và chạy

```bash
cd recruitment_app
python -m pip install -r requirements.txt
python main.py
```

Cổng ứng tuyển dành cho **người ứng tuyển** (không cần đăng nhập) chạy độc lập:

```bash
python apply.py
```

Tùy chọn dòng lệnh:

```bash
python main.py --help
python main.py --version
python main.py --data-dir "D:/du_lieu_tuyen_dung"
python main.py --reset-sample
```

- `--data-dir`: dùng thư mục dữ liệu khác (backup, exports, logs cũng nằm trong đó).
- `--reset-sample`: sau khi đăng nhập bằng tài khoản Quản trị viên, sinh lại dữ liệu mẫu.

---

## 4. Tài khoản

> **Bản nộp kèm sẵn dữ liệu mẫu** trong `data/` (6 vị trí, 20 ứng viên, 22 hồ sơ,
> 16 lịch phỏng vấn), nên mở ứng dụng là có dữ liệu để xem ngay.
> Tài khoản `admin` đã được tạo; mật khẩu tạm thời nằm trong `data/FIRST_RUN_ADMIN.txt`
> và ứng dụng sẽ yêu cầu đổi ở lần đăng nhập đầu tiên.
> Muốn thử lại luồng "lần chạy đầu", xóa thư mục `data/` rồi chạy lại.

### Lần chạy đầu tiên

Ứng dụng tự tạo tài khoản **`admin`** với **mật khẩu ngẫu nhiên**. Mật khẩu tạm thời được
ghi vào:

```
data/FIRST_RUN_ADMIN.txt
```

Đăng nhập bằng tài khoản này, đổi mật khẩu ngay khi được nhắc, sau đó **xóa file**
`FIRST_RUN_ADMIN.txt`. Mật khẩu không được hard-code trong mã nguồn.

### Tài khoản demo

Sau khi chọn *Dữ liệu → Sinh dữ liệu mẫu*, ứng dụng tạo thêm:

| Tên đăng nhập | Mật khẩu | Vai trò |
|---|---|---|
| `hr01` | `Demo@12345` | Nhân viên tuyển dụng |
| `hr02` | `Demo@12345` | Nhân viên tuyển dụng |

> Mật khẩu demo chỉ phục vụ trình diễn. Khi dùng thật, hãy đổi mật khẩu hoặc xóa tài khoản demo.

### Phân quyền

| Quyền | Quản trị viên | Nhân viên tuyển dụng |
|---|:---:|:---:|
| Xem/sửa vị trí, ứng viên; tạo hồ sơ; pipeline; phỏng vấn; thống kê; xuất báo cáo | ✔ | ✔ |
| Xóa vị trí / ứng viên | ✔ | – |
| Mở lại hồ sơ đã kết thúc | ✔ | – |
| Sinh dữ liệu mẫu, lấy việc làm từ API | ✔ | – |
| Sao lưu / khôi phục | ✔ | – |
| Quản lý tài khoản (đổi vai trò, khóa, đặt lại mật khẩu) | ✔ | – |

Quyền được kiểm tra ở **cả giao diện và tầng nghiệp vụ** (`QuanLiCoSo._yeu_cau`).

Tài khoản bị khóa sau **5 lần** đăng nhập sai, khóa tạm **120 giây**.

---

## 5. Hướng dẫn sử dụng

### Tab Vị trí
Thêm/sửa vị trí, chọn phòng ban, số lượng, khoảng lương, ngày mở – hạn nộp, trạng thái và
các kỹ năng yêu cầu. Danh sách bên trái hỗ trợ tìm kiếm, lọc phòng ban, chỉ hiện vị trí đang tuyển.

### Tab Ứng viên
Nhập họ tên, email, số điện thoại, ngày sinh, nguồn, kỹ năng, đường dẫn CV và chọn vị trí
ứng tuyển. Có chế độ xem bảng hoặc xem thẻ (`TheUngVien`). Tìm kiếm không phân biệt dấu;
khi không khớp chính xác, ứng dụng gợi ý tên gần giống bằng `difflib`.

### Tab Pipeline
Cây hồ sơ nhóm theo 6 giai đoạn, kèm cột *Nguồn*, *Kết quả vòng* và *Trạng thái hồ sơ*.
Bảng *Lịch sử từng vòng đã qua* nằm dưới thẻ ứng viên. Chọn một hồ sơ để xem lịch sử, sau đó:

- **Đánh giá Đạt / Không đạt**: ghi kết quả cho vòng hiện tại (Không đạt → tự loại hồ sơ).
- **Chuyển vòng**: chỉ thành công khi vòng hiện tại có kết quả *Đạt*.
- **Loại ứng viên**: chuyển trạng thái sang *Bị loại*.
- **Đặt lịch PV**: mở tab Phỏng vấn với hồ sơ được chọn sẵn.
- **Mở lại hồ sơ**: chỉ Quản trị viên.

Nhấp đúp để xem cửa sổ chi tiết (thẻ ứng viên, lịch sử, lịch phỏng vấn).

### Cổng ứng tuyển (dành cho người ứng tuyển)
Mở bằng `python apply.py`, nút **Nộp hồ sơ ứng tuyển** ở cửa sổ đăng nhập, hoặc menu
*Công cụ → Cổng ứng tuyển* (chế độ xem trước). Người nộp hồ sơ:

1. Chọn một vị trí **đang tuyển** (đã đóng hoặc quá hạn sẽ bị ẩn).
2. Điền họ tên, email, số điện thoại, ngày sinh, kỹ năng; có thể thêm giới thiệu và đường dẫn CV.
3. Bảng *Điều kiện xét duyệt* báo ✔/✖ theo từng mục; nút **Gửi hồ sơ** chỉ bật khi
   tất cả hợp lệ và đã đánh dấu xác nhận thông tin.
4. Gửi xong, hệ thống trả về mã hồ sơ (VD `APP023`); hồ sơ nằm ở giai đoạn *Ứng tuyển*,
   trạng thái *Đang xử lý*, nguồn *Cổng ứng tuyển* và hiện ngay trong tab Pipeline.

Nhân viên tuyển dụng đang mở ứng dụng chỉ cần bấm **F5 (Làm mới dữ liệu)** để thấy hồ sơ mới.
Mỗi email chỉ được ứng tuyển một lần cho một vị trí; nếu email đã có trong hệ thống, thông tin
liên hệ sẽ được cập nhật theo lần nộp mới nhất.

### Tab Phỏng vấn
Chọn hồ sơ, vòng, ngày (DateEntry), giờ, người phỏng vấn, hình thức trực tuyến/tại văn phòng.
Không cho đặt lịch trong quá khứ, trùng vòng hoặc trùng người phỏng vấn trong vòng 60 phút.
Nhập điểm 1–10 và kết quả; *Không đạt* sẽ tự loại hồ sơ.

### Tab Thống kê
Funnel 6 giai đoạn, tỷ lệ chuyển đổi, tỷ lệ đạt, thống kê nguồn ứng viên. Có bộ lọc theo
vị trí và khoảng ngày, nút xuất báo cáo.

### Tab Quản trị (chỉ Quản trị viên)
- **Tài khoản**: thêm, đổi vai trò, khóa/mở khóa, đặt lại mật khẩu, xóa.
- **Sao lưu / Khôi phục**: tạo file `.zip`, chọn bản để khôi phục (tự tạo bản
  `before_restore` trước khi ghi đè).
- **Nhật ký hoạt động**: xem 100 dòng gần nhất, mở file log.

### Menu
- **Tệp**: xuất báo cáo CSV/JSON/TXT hoặc xuất tất cả.
- **Dữ liệu**: làm mới (F5), sao lưu, sinh dữ liệu mẫu.
- **Công cụ**: cổng ứng tuyển, lấy việc làm từ API/Crawl, thông tin hệ thống.
- **Tài khoản**: đổi mật khẩu, quản lý tài khoản, đăng xuất.
- **Trợ giúp**: hướng dẫn, giới thiệu.

Phím tắt: `F5` làm mới, `Ctrl+Q` thoát, `Ctrl+F` tìm kiếm, `Delete` xóa dòng đang chọn,
nhấp đúp để xem chi tiết.

---

## 6. Dữ liệu

Toàn bộ dữ liệu nằm trong `data/`:

| File | Nội dung |
|---|---|
| `users.json` | Tài khoản (mật khẩu băm PBKDF2 + salt) |
| `positions.json` | Vị trí tuyển dụng |
| `candidates.json` | Ứng viên |
| `applications.json` | Hồ sơ ứng tuyển + lịch sử từng vòng |
| `interviews.json` | Lịch phỏng vấn + đánh giá |
| `crawled_jobs.json` | Dữ liệu việc làm đã lấy từ API |
| `crawled_jobs_offline.json` | Dữ liệu offline dự phòng |

`KhoDuLieuJson` ghi an toàn: tạo file `.bak`, ghi file `.tmp` rồi `os.replace`.
Nếu JSON sai định dạng, ứng dụng báo lỗi kèm gợi ý khôi phục từ `.bak`/backup.

Các thư mục tự sinh (đều nằm trong `data/`): `data/backup/`, `data/exports/`, `data/logs/`.

---

## 7. API / Crawl việc làm

Trong menu *Công cụ → Lấy việc làm từ API/Crawl…*:

1. Nhập từ khóa, số tin cần lấy, bấm **Lấy từ API** (nguồn Remotive, JSON công khai).
2. Nếu không có mạng, bấm **Dùng dữ liệu offline**.
3. Chọn một hoặc nhiều tin, xem chi tiết, bấm **Nhập thành vị trí**.

Yêu cầu `requests`. Khi lỗi mạng/timeout, ứng dụng hiển thị thông báo tiếng Việt và đề nghị
chuyển sang dữ liệu offline. Tiêu đề trùng với vị trí đang tuyển sẽ được bỏ qua.

---

## 8. Cấu trúc mã nguồn

```
recruitment_app/
├── main.py              # điểm vào, tham số dòng lệnh, vòng lặp đăng nhập
├── apply.py             # cổng ứng tuyển cho người ứng tuyển (không cần đăng nhập)
├── cau_hinh.py          # đường dẫn, font, màu, kích thước
├── hang_so.py           # STAGES, quyền, regex, màu trạng thái
├── ngu_canh.py          # NguCanhUngDung: nối Manager/Service
├── models/               # ThucTheCoSo (ABC), ViTri, UngVien, HoSoUngTuyen,
│                         # PhongVan (TrucTuyen/NgoaiTuyen), DanhGia, NguoiDung
├── managers/             # QuanLiCoSo + 6 manager nghiệp vụ
├── storage/              # KhoDuLieuJson, DichVuSaoLuu
├── services/             # DichVuBaoCao, TaoDuLieuMau, DichVuNhapCongViec,
│                         # CongUngTuyen (nộp hồ sơ công khai)
├── ui/                   # cua_so_dang_nhap, cua_so_chinh, 6 tab,
│                         # hop_thoai_nhap_cong_viec, cua_so_ung_tuyen
│   └── widgets/          # TheUngVien, BieuDoPhieu, o_nhap_co_nhan, BangDuLieu
├── utils/                # kiem_tra_du_lieu, bao_mat, nhat_ky,
│                         # thong_tin_he_thong, ngoai_le
├── data/                 # dữ liệu JSON + backup/, exports/, logs/
└── docs/                 # báo cáo, ảnh chụp, slide
```

### Điểm kỹ thuật nổi bật

- **OOP**: `ThucTheCoSo(ABC)`; `PhongVan` → `PhongVanTrucTuyen`/`PhongVanNgoaiTuyen`;
  `NguoiDung(ABC)` → `NguoiDungQuanTri`/`NguoiDungTuyenDung`, ghi đè `cac_quyen()`.
- **Kiểu dữ liệu**: `tuple` cho `STAGES`, `set` cho kỹ năng, `dict` cho JSON, `list` cho bản ghi.
- **Regex**: email, số điện thoại Việt Nam, ngày `dd/mm/yyyy`, mã `POS/CAN/APP/INT`, username.
- **Ngoại lệ tùy chỉnh**: `LoiKiemTra`, `LoiTrungLap`, `LoiKhongTimThay`,
  `TuChoiQuyen`, `LoiNghiepVu`, `LoiLuuTru`.
- **Ghi JSON an toàn**: `.bak` → `.tmp` → `os.replace`.
- **Module `sys`**: `sys.argv` (tham số dòng lệnh), `utils/thong_tin_he_thong.py` (phiên bản Python,
  hệ điều hành, đường dẫn) và `sys.frozen` khi đóng gói.
- **Widget nâng cao**: Treeview, DateEntry (tkcalendar), Canvas (funnel/cột), Menu,
  custom `TheUngVien` kế thừa `tk.Frame`.

---

## 9. Xử lý sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| Không mở được file JSON | Khôi phục từ `data/backup/` hoặc file `.bak` tương ứng trong `data/` |
| Quên mật khẩu admin | Dùng tài khoản admin khác; nếu chỉ còn một admin, khôi phục bản backup trước đó |
| Không cài được `tkcalendar` | Ứng dụng tự dùng ô nhập ngày `dd/mm/yyyy` |
| API lỗi / không có mạng | Dùng nút **Dữ liệu offline** trong hộp thoại lấy việc làm |
| Giao diện bị thu nhỏ trên Windows | Chỉnh *Settings → Display → Scale* hoặc dùng độ phân giải ≥ 1280×720 |
| Nút **Gửi hồ sơ** ở cổng ứng tuyển bị mờ | Chọn vị trí đang tuyển, điền đủ họ tên/email/SĐT/ngày sinh/kỹ năng và tick xác nhận thông tin |
| Hồ sơ mới nộp không thấy trong app đang mở | Bấm **F5** (Làm mới dữ liệu) để đọc lại từ đĩa |
| Lỗi không mong muốn | Xem chi tiết trong `data/logs/activity.log` |
