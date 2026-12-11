# PHÂN CÔNG NHIỆM VỤ – NHÓM 7

**Lớp:** Python 04  
**Đề tài 23:** RecruitHub – Hệ thống quản lý tuyển dụng  
**Giai đoạn:** Hoàn thiện ứng dụng (thay cho phân công tuần 1 – viết khung class trong `classes/`)

## Thành viên và phân công

| STT | Họ và tên | MSSV | Vai trò | Tài khoản GitHub |
|:---:|-----------|------|---------|------------------|
| 1 | Lưu Trọng Ngân | 2001240290 | Nhóm trưởng | Nganchuai |
| 2 | Hồ Minh Chiến | 2001240051 | Thành viên | Minh Chien |
| 3 | Nguyễn Thế Bảo | 2044240029 | Thành viên | nguyenthebaoa7pbc2021-coder |

Nhóm chia việc **theo chức năng**: mỗi người làm trọn một nhóm chức năng (lớp dữ liệu → xử lý nghiệp vụ → giao diện).
Nhóm trưởng xây **nền tảng chung** và **luồng tuyển dụng cốt lõi**; phần **giao diện chia đều** cho 3 người.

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
| | **Kiểm thử (51 bài) và tài liệu** | `kiem_thu.py`, `README.md`, `HUONG_DAN_SU_DUNG.md` |
| **Hồ Minh Chiến** | **Quản lý vị trí:** thêm/sửa/xóa, giao nhân viên phụ trách, tự đóng khi hết hạn | `models/vi_tri.py`, `managers/quan_li_vi_tri.py` |
| | **Quản lý ứng viên:** thêm/sửa/xóa, tìm kiếm, chống trùng, **regex email và số điện thoại**, lưu CV | `models/ung_vien.py`, `managers/quan_li_ung_vien.py`, `utils/kiem_tra_du_lieu.py` |
| | **Phỏng vấn & đánh giá:** đặt/dời/hủy lịch đúng vòng, người phỏng vấn là nhân viên phụ trách, chống trùng giờ, chấm điểm | `models/phong_van.py`, `models/danh_gia.py`, `managers/quan_li_phong_van.py` |
| | **Cổng ứng tuyển:** ứng viên tự nộp hồ sơ | `services/cong_ung_tuyen.py`, `apply.py` |
| **Nguyễn Thế Bảo** | **Thống kê:** funnel, nguồn ứng viên, tỷ lệ đạt, tiến độ theo nhân viên | `managers/quan_li_thong_ke.py` |
| | **Xuất báo cáo** CSV / JSON / TXT | `services/dich_vu_bao_cao.py` |
| | **Sao lưu – khôi phục, nhật ký hoạt động, thông tin hệ thống** | `storage/dich_vu_sao_luu.py`, `utils/nhat_ky.py`, `utils/thong_tin_he_thong.py` |
| | **Dữ liệu mẫu, lấy việc làm từ API** | `services/tao_du_lieu_mau.py`, `services/dich_vu_nhap_cong_viec.py` |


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

## Quy ước commit

- Mỗi người chỉ commit các tệp thuộc phần của mình (theo bảng trên).
- Lời nhắn commit ghi rõ người và nội dung, ví dụ: `TV2 Chien: giao dien tab Phong van`.
- Trước khi up: `git pull` để lấy phần của bạn khác, tránh xung đột.
- Không up thư mục `data/` (đã có trong `.gitignore`).
