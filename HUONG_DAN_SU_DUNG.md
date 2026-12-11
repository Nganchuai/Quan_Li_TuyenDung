# Hướng dẫn sử dụng – RecruitHub (Hệ thống quản lý tuyển dụng)

Tài liệu này hướng dẫn từng bước, từ lúc mở ứng dụng, đăng nhập cho tới mọi thao tác hằng ngày của
**Quản trị viên** và **Nhân viên tuyển dụng**.

---

## Mục lục

1. [Khởi động ứng dụng](#1-khởi-động-ứng-dụng)
2. [Tài khoản và đăng nhập](#2-tài-khoản-và-đăng-nhập)
3. [Vai trò và quyền hạn](#3-vai-trò-và-quyền-hạn)
4. [Giao diện chính](#4-giao-diện-chính)
5. [Quy trình tuyển dụng từ đầu đến cuối](#5-quy-trình-tuyển-dụng-từ-đầu-đến-cuối)
6. [Hướng dẫn từng tab](#6-hướng-dẫn-từng-tab)
7. [Cổng ứng tuyển cho ứng viên](#7-cổng-ứng-tuyển-cho-ứng-viên)
8. [Quy tắc nghiệp vụ hệ thống tự kiểm tra](#8-quy-tắc-nghiệp-vụ-hệ-thống-tự-kiểm-tra)
9. [Phím tắt](#9-phím-tắt)
10. [Câu hỏi thường gặp](#10-câu-hỏi-thường-gặp)

---

## 1. Khởi động ứng dụng

Cài thư viện (chỉ cần làm một lần):

```powershell
pip install -r requirements.txt
```

Chạy ứng dụng. **Lưu ý: phải đứng trong thư mục `recruitment_app`.**

```powershell
cd recruitment_app
python main.py
```

Dữ liệu được lưu dạng JSON trong thư mục `data/`, nên đóng ứng dụng rồi mở lại dữ liệu vẫn còn.

---

## 2. Tài khoản và đăng nhập

### 2.1. Lần chạy đầu tiên

Khi chạy lần đầu, hệ thống tự tạo tài khoản quản trị **`admin`** với một mật khẩu tạm thời ngẫu nhiên.

1. Mở tệp **`data/FIRST_RUN_ADMIN.txt`** để xem mật khẩu tạm thời.
2. Đăng nhập bằng `admin` và mật khẩu đó.
3. Hệ thống yêu cầu **đổi mật khẩu** ngay. Hãy đặt mật khẩu mới của bạn.
4. Sau khi đổi, nên **xóa tệp `FIRST_RUN_ADMIN.txt`** để mật khẩu cũ không bị lộ.

### 2.2. Đăng nhập

1. Nhập **Tên đăng nhập** và **Mật khẩu**.
2. Bấm **Đăng nhập** hoặc nhấn **Enter**.
3. Có thể tick **Hiện mật khẩu** để kiểm tra lại mật khẩu vừa gõ.

Nếu nhập sai, thông báo hiện ngay dưới ô mật khẩu kèm số lần thử còn lại. Sai **5 lần liên tiếp** thì
tài khoản bị **khóa tạm 120 giây**.

### 2.3. Chưa có tài khoản / quên mật khẩu

- Hệ thống **không cho tự đăng ký**. Tài khoản do Quản trị viên cấp (xem [mục 6.6](#66-tab-quản-trị-chỉ-quản-trị-viên)).
- Quên mật khẩu: bấm **Quên mật khẩu?** để xem hướng dẫn, rồi nhờ Quản trị viên **Đặt lại mật khẩu**.
  Bạn sẽ nhận mật khẩu tạm thời và phải đổi lại ở lần đăng nhập kế tiếp.

### 2.4. Đổi mật khẩu và đăng xuất

- **Đổi mật khẩu:** nút *Đổi mật khẩu* ở góc dưới thanh bên trái, hoặc menu **Tài khoản → Đổi mật khẩu…**
  Mật khẩu tối thiểu 8 ký tự, phải có cả chữ cái và chữ số.
- **Đăng xuất:** nút *Đăng xuất* (màu đỏ) hoặc menu **Tài khoản → Đăng xuất**. Màn hình đăng nhập sẽ
  hiện lại để người khác đăng nhập.

### 2.5. Tài khoản dùng thử

Dữ liệu mẫu kèm theo bản nộp đã có sẵn ba tài khoản nhân viên (mật khẩu `Demo@12345`):

| Tên đăng nhập | Họ tên | Vị trí phụ trách |
|---|---|---|
| `hr01` | Lưu Trọng Ngân | POS005, POS006, POS007 |
| `hr02` | Hồ Minh Chiến | POS003, POS004 |
| `hr03` | Nguyễn Thế Bảo | POS001, POS002 |

Họ tên nhân viên cũng là tên **người phỏng vấn** trên lịch. Nếu thiếu, **Dữ liệu → Sinh dữ liệu mẫu…** sẽ tạo lại.
Các tài khoản này chỉ để trình diễn; khi dùng thật, hãy khóa/xóa chúng hoặc đổi mật khẩu.

---

## 3. Vai trò và quyền hạn

Hệ thống có hai vai trò:

| Chức năng | Quản trị viên | Nhân viên tuyển dụng |
|---|:---:|:---:|
| Dữ liệu được xem | Toàn hệ thống | Chỉ vị trí được giao và hồ sơ thuộc vị trí đó |
| Tạo/sửa vị trí, **giao nhân viên phụ trách** | ✔ | – |
| Thêm/sửa ứng viên, tạo hồ sơ ứng tuyển | ✔ | ✔ |
| Chuyển vòng, loại ứng viên, ghi kết quả | – | ✔ |
| Đặt lịch, dời/hủy lịch, đánh giá phỏng vấn | – | ✔ |
| Xóa hồ sơ ứng tuyển (trừ hồ sơ đã tuyển) | ✔ | ✔ (vị trí mình phụ trách) |
| Xóa ứng viên (trừ ứng viên đã tuyển) | ✔ | ✔ (nếu mọi hồ sơ của ứng viên thuộc vị trí mình) |
| Xóa vị trí, mở lại hồ sơ | ✔ | – |
| Thống kê và xuất báo cáo | ✔ toàn hệ thống + tiến độ từng nhân viên | ✔ phần việc của mình |
| Quản lý tài khoản, sao lưu/khôi phục, dữ liệu mẫu | ✔ | – |

Các nút không thuộc quyền của bạn sẽ bị làm mờ. Dù vậy, hệ thống vẫn kiểm tra quyền ở tầng xử lý,
nên không thể lách qua giao diện.

---

## 4. Giao diện chính

- **Thanh bên trái:** chuyển giữa các tab *Vị trí, Ứng viên, Pipeline, Phỏng vấn, Thống kê* (và
  *Quản trị* nếu là Quản trị viên). Bên dưới là thẻ thông tin người đang đăng nhập.
  Mục *Phỏng vấn* hiện thêm **"• N hôm nay"** khi có lịch phỏng vấn trong ngày chưa đánh giá.
- **Đầu trang:** tên tab, mô tả và nút **⟳ Làm mới (F5)** để đọc lại dữ liệu mới nhất.
- **Thanh trạng thái (dưới cùng):** người dùng hiện tại, số ứng viên/vị trí/hồ sơ/lịch PV, ngày hôm nay.
- **Thanh menu:** *Tệp* (xuất báo cáo, thoát), *Dữ liệu* (làm mới, sao lưu, khôi phục, dữ liệu mẫu),
  *Công cụ* (cổng ứng tuyển, lấy việc làm từ API), *Tài khoản*, *Trợ giúp*.

---

## 5. Quy trình tuyển dụng từ đầu đến cuối

Một hồ sơ đi qua các giai đoạn theo đúng thứ tự, **không được nhảy cóc**:

```
Ứng tuyển → Sàng lọc hồ sơ → Phỏng vấn vòng 1 → Phỏng vấn vòng 2 → Offer → Đã tuyển
```

| Bước | Ai làm | Làm ở đâu |
|---|---|---|
| 1. Tạo vị trí tuyển dụng, chọn nhân viên phụ trách | Quản trị viên | Tab **Vị trí** |
| 2. Tiếp nhận hồ sơ (nhập tay hoặc ứng viên tự nộp qua cổng) | Nhân viên / ứng viên | Tab **Ứng viên** hoặc **Cổng ứng tuyển** |
| 3. Chuyển hồ sơ sang *Sàng lọc hồ sơ* | Nhân viên | Tab **Pipeline** |
| 4. Đặt lịch phỏng vấn cho vòng hiện tại | Nhân viên | Tab **Phỏng vấn** |
| 5. Sau buổi phỏng vấn, nhập điểm và kết quả | Nhân viên | Tab **Phỏng vấn** |
| 6. Đạt → chuyển vòng kế tiếp, lặp lại bước 4–5 | Nhân viên | Tab **Pipeline** |
| 7. Qua *Offer* → chuyển sang *Đã tuyển* | Nhân viên | Tab **Pipeline** |
| 8. Theo dõi kết quả, xuất báo cáo | Cả hai | Tab **Thống kê** |

Kết quả **Không đạt** ở bất kỳ vòng nào sẽ tự động **loại** hồ sơ.

---

## 6. Hướng dẫn từng tab

### 6.1. Tab Vị trí

**Quản trị viên – thêm vị trí mới:**

1. Bấm **Làm mới** dưới form để xóa trắng các ô.
2. Nhập **Tên vị trí** (bắt buộc) và chọn **Nhân viên phụ trách**.
3. Chọn **Phòng ban**, **Số lượng tuyển**, **Lương tối thiểu / tối đa**.
4. Chọn **Ngày mở tuyển** và **Hạn nộp hồ sơ** bằng lịch.
5. Nhập **Kinh nghiệm tối thiểu**, chọn **Trạng thái** (Đang tuyển / Tạm dừng / Đã đóng).
6. Thêm **Yêu cầu kỹ năng**: gõ tên kỹ năng rồi bấm **+**; chọn một kỹ năng rồi bấm **Bớt** để bỏ.
7. Nhập **Mô tả công việc**, bấm **Thêm**.

**Sửa / giao lại vị trí:** chọn vị trí trong bảng, thay đổi thông tin (ví dụ đổi *Nhân viên phụ trách*),
bấm **Sửa**. **Xóa:** chọn vị trí, bấm **Xóa** và xác nhận.

**Tìm kiếm:** gõ vào ô *Tìm kiếm*, chọn *Phòng ban*, tick *Chỉ đang tuyển*, rồi bấm **Lọc**.

> Nhân viên chỉ **xem** được các vị trí mình phụ trách, không thêm/sửa/xóa được.
> Vị trí quá hạn nộp hoặc đã tuyển đủ số lượng sẽ tự chuyển sang **Đã đóng**.

### 6.2. Tab Ứng viên

**Thêm ứng viên và tạo hồ sơ:**

1. Nhập **Họ tên**, **Email**, **Số điện thoại** (hệ thống kiểm tra đúng định dạng), ngày sinh,
   kinh nghiệm, nguồn ứng viên, kỹ năng…
2. Bấm **Thêm**. Nếu email hoặc số điện thoại đã tồn tại, hệ thống sẽ cảnh báo trùng.
3. Để tạo hồ sơ ứng tuyển cùng lúc, chọn **Vị trí ứng tuyển** trong form trước khi bấm **Thêm**.
   Với ứng viên đã có nhưng chưa có hồ sơ, chọn ứng viên, chọn vị trí rồi bấm **Sửa**.
   Hồ sơ mới luôn bắt đầu ở giai đoạn **Ứng tuyển**.

**Xem dạng Bảng hoặc Thẻ:** chuyển giữa hai chế độ. Chế độ *Thẻ* hiển thị mỗi ứng viên thành một thẻ
có ảnh đại diện, vị trí và giai đoạn hiện tại.

**Sửa:** chọn ứng viên, sửa thông tin, bấm **Sửa**.
**Xóa ứng viên:** chọn ứng viên, bấm **Xóa**. Nếu ứng viên còn hồ sơ, hệ thống hỏi có
xóa kèm toàn bộ hồ sơ và lịch phỏng vấn không. Nhân viên chỉ xóa được ứng viên mà mọi hồ sơ đều thuộc
vị trí mình phụ trách; ứng viên đã được tuyển thì không ai xóa được.

**CV của ứng viên:** bấm **Chọn file…** để đính kèm CV (PDF, DOC, DOCX, tối đa 5 MB), bấm **Mở CV** để xem.
Khi lưu, hệ thống **chép tệp vào thư mục `data/cv/`** và đặt tên theo mã ứng viên (ví dụ `data/cv/CAN012.pdf`),
nên xóa hoặc di chuyển tệp gốc trên máy cũng không mất CV. Xóa ứng viên thì CV cũng bị xóa; bản sao lưu
có kèm cả thư mục CV.

### 6.3. Tab Pipeline

Cây bên trái nhóm hồ sơ theo **giai đoạn**. Có thể lọc theo vị trí, tìm theo tên ứng viên, tick
**Ẩn hồ sơ đã kết thúc**. Chọn một hồ sơ để xem thẻ ứng viên và **Lịch sử các vòng** bên phải.

| Nút | Tác dụng |
|---|---|
| **Chuyển vòng ▶** | Đưa hồ sơ sang giai đoạn kế tiếp. Vòng hiện tại phải có kết quả **Đạt**. |
| **Loại ứng viên** | Kết thúc hồ sơ, có thể ghi lý do. |
| **Đặt lịch PV** | Mở tab Phỏng vấn với hồ sơ và vòng đã chọn sẵn. |
| **Xem chi tiết** | Xem đầy đủ thông tin hồ sơ, lịch sử vòng và các buổi phỏng vấn. |
| **Đánh giá Đạt ✔ / Không đạt ✘** | Ghi nhanh kết quả cho vòng hiện tại (dùng cho vòng *Ứng tuyển*, *Offer*). |
| **Xóa hồ sơ** | Xóa hồ sơ và lịch phỏng vấn của nó (xem điều kiện bên dưới). |
| **Mở lại hồ sơ** | *(Quản trị viên)* Mở lại hồ sơ đã kết thúc để xử lý tiếp. |

**Xóa hồ sơ:**

1. Chọn hồ sơ trong cây (nhân viên chỉ thấy hồ sơ thuộc vị trí mình phụ trách).
2. Bấm **Xóa hồ sơ** và xác nhận. Lịch phỏng vấn của hồ sơ cũng bị xóa; thao tác **không hoàn tác được**.

Hồ sơ **Đã tuyển** không xóa được vì cần giữ lại làm hồ sơ nhân sự.

**Xem CV:** chọn hồ sơ rồi bấm **📄 Mở CV ứng viên**; CV mở bằng chương trình mặc định của máy
(trình đọc PDF hoặc Word).

### 6.4. Tab Phỏng vấn

**Đặt lịch phỏng vấn:**

1. Ở ô **Vòng phỏng vấn**, chọn một vòng để lọc ra các ứng viên đang ở vòng đó
   (hoặc để *Tất cả vòng*).
2. Chọn **Hồ sơ ứng tuyển**. Ô *Vòng phỏng vấn* **tự chuyển** về đúng vòng hiện tại của ứng viên.
3. Chọn **Ngày phỏng vấn**, **Giờ**. Ô **Người phỏng vấn** tự điền họ tên nhân viên phụ trách vị trí, không cần gõ.
4. Chọn **Hình thức**: *Trực tuyến* (nhập Link họp) hoặc *Tại văn phòng* (nhập Phòng họp, Địa chỉ).
5. Bấm **Đặt lịch**.

Chỉ hồ sơ đang ở *Sàng lọc hồ sơ*, *Phỏng vấn vòng 1* hoặc *Phỏng vấn vòng 2* mới đặt lịch được.
Hồ sơ mới ở *Ứng tuyển* phải được chuyển sang *Sàng lọc hồ sơ* ở tab Pipeline trước.

**Dời lịch / Hủy lịch:** chọn một dòng trong bảng lịch, chỉnh ngày giờ rồi bấm **Dời lịch**, hoặc bấm
**Hủy lịch**.

**Nhập đánh giá sau buổi phỏng vấn:**

1. Chọn buổi phỏng vấn trong bảng.
2. Kéo thanh **Điểm (1–10)**, chọn **Đạt / Không đạt**, ghi nhận xét.
3. Bấm **Lưu đánh giá**. Kết quả tự cập nhật sang Pipeline; *Không đạt* sẽ loại hồ sơ.

Bộ lọc **Từ ngày / Đến ngày** phía trên giúp xem lịch theo khoảng thời gian.

### 6.5. Tab Thống kê

- **Funnel tuyển dụng:** số hồ sơ ở từng giai đoạn và tỷ lệ chuyển đổi giữa các vòng. Rê chuột lên
  từng tầng để xem chi tiết.
- **Số liệu tổng hợp:** tổng hồ sơ, đã tuyển, tỷ lệ đạt, số buổi phỏng vấn, điểm trung bình, nguồn tốt nhất…
- **Số ứng viên và tỷ lệ đạt theo nguồn:** so sánh hiệu quả TopCV, LinkedIn, giới thiệu, cổng ứng tuyển…
- **Tiến độ theo nhân viên tuyển dụng** *(chỉ Quản trị viên)*: số vị trí, hồ sơ đang xử lý, số đã
  tuyển trên số cần tuyển, số lịch phỏng vấn trong 7 ngày tới của từng nhân viên.

Lọc theo **Vị trí** và **Từ ngày / Đến ngày**, bấm **Thống kê**. Bấm **Xuất CSV / JSON / TXT** để lưu báo cáo,
hoặc dùng menu **Tệp → Xuất tất cả báo cáo**.

Quản trị viên xem số liệu **toàn hệ thống**; nhân viên chỉ xem số liệu của **các vị trí mình phụ trách**.

### 6.6. Tab Quản trị (chỉ Quản trị viên)

**Tài khoản:**

| Thao tác | Cách làm |
|---|---|
| Tạo tài khoản | Bấm **Thêm tài khoản**, nhập tên đăng nhập (4–20 ký tự: chữ, số, `_`), họ tên, vai trò, mật khẩu (hoặc **Tạo mật khẩu ngẫu nhiên**), bấm **Tạo tài khoản**. |
| Đổi vai trò | Chọn tài khoản, bấm **Đổi vai trò**. |
| Khóa / mở khóa | Chọn tài khoản, bấm **Khóa / Mở khóa**. |
| Đặt lại mật khẩu | Chọn tài khoản, bấm **Đặt lại mật khẩu**; người dùng phải đổi mật khẩu ở lần đăng nhập sau. |
| Xóa tài khoản | Chọn tài khoản, bấm **Xóa**. |

Không thể tự khóa, tự xóa hay tự hạ quyền tài khoản đang đăng nhập, và hệ thống luôn giữ ít nhất một
Quản trị viên. Nhân viên **còn phụ trách vị trí chưa đóng** thì không khóa/xóa/đổi vai trò được: hãy
giao các vị trí đó cho người khác ở tab Vị trí trước.

**Sao lưu / Khôi phục:** bấm **Sao lưu ngay** để tạo bản `.zip` trong `data/backup/`. Chọn một bản
và bấm **Khôi phục bản đã chọn** để quay lại. Trước khi khôi phục, hệ thống tự sao lưu dữ liệu hiện tại.

**Nhật ký hoạt động:** xem ai đã làm gì và lúc nào (đăng nhập, chuyển vòng, xóa…), có nút **Mở file nhật ký**.

**Dữ liệu mẫu:** menu **Dữ liệu → Sinh dữ liệu mẫu…** tạo nhanh vị trí, ứng viên (kèm CV mẫu dạng PDF), hồ sơ
và lịch phỏng vấn để trình diễn; các vị trí được chia sẵn cho `hr01`, `hr02`, `hr03`.

### 6.7. Lấy việc làm từ API (chỉ Quản trị viên)

Dùng để tạo nhanh vị trí từ tin tuyển dụng thật trên mạng, khỏi phải gõ tay.

1. Menu **Công cụ → Lấy việc làm từ API/Crawl…**.
2. Nhập **Từ khóa** (ví dụ `python`, `marketing`) và **Số tin** (1–50), bấm **Lấy từ API**.
   - Để trống từ khóa: lấy tin mới nhất từ **Remotive**.
   - Có từ khóa: lấy từ **Jobicy**, đã lọc đúng theo từ khóa. Dòng trạng thái ghi rõ nguồn và số tin.
3. Không có mạng: bấm **Dùng dữ liệu offline** để dùng tin đã lưu lần trước hoặc dữ liệu mẫu.
4. Chọn một hoặc nhiều tin (giữ Ctrl/Shift), xem khung *Chi tiết tin tuyển dụng*; nhấp đúp để mở tin gốc trên trình duyệt.
5. Bấm **Nhập thành vị trí**. Vị trí mới xuất hiện ở tab **Vị trí** (phòng ban được đoán theo ngành, hạn nộp 30 ngày);
   nhớ chọn **Nhân viên phụ trách** cho vị trí đó.

---

## 7. Cổng ứng tuyển cho ứng viên

Ứng viên tự nộp hồ sơ mà **không cần tài khoản**:

1. Ở màn hình đăng nhập, bấm **Bạn là ứng viên? Nộp hồ sơ trực tuyến →**
   (hoặc menu **Công cụ → Cổng ứng tuyển** khi đã đăng nhập).
2. **Chọn vị trí tuyển dụng** đang mở và xem *Điều kiện xét duyệt*.
3. Điền **thông tin ứng viên**, có thể đính kèm tệp CV (PDF/Word, tối đa 5 MB). Tệp được lưu vào `data/cv/`;
   nhân viên xem bằng nút **Mở CV** ở tab Ứng viên hoặc tab Pipeline.
4. Tick ô xác nhận thông tin, bấm **Gửi hồ sơ ứng tuyển**.

Hồ sơ tự vào giai đoạn *Ứng tuyển* của vị trí đó và hiện cho **nhân viên phụ trách** sau khi họ bấm **F5**.

---

## 8. Quy tắc nghiệp vụ hệ thống tự kiểm tra

| Quy tắc | Hệ thống xử lý |
|---|---|
| Chuyển vòng khi vòng hiện tại chưa *Đạt* | Từ chối |
| Đặt lịch cho vòng khác vòng hiện tại (nhảy cóc) | Từ chối |
| Đặt hoặc dời lịch vào thời điểm đã qua | Từ chối |
| Người phỏng vấn hoặc ứng viên bị trùng giờ (mỗi buổi tính 60 phút) | Từ chối, báo mã lịch bị trùng |
| Đặt lịch phỏng vấn | Người phỏng vấn tự lấy là nhân viên phụ trách vị trí; đổi người phụ trách thì lịch chưa diễn ra đổi theo |
| Đặt lịch cho vị trí chưa giao nhân viên phụ trách | Từ chối, nhắc admin giao vị trí trước |
| Đánh giá buổi phỏng vấn chưa diễn ra | Từ chối |
| Sửa đánh giá của vòng cũ sau khi hồ sơ đã sang vòng mới | Từ chối |
| Kết quả *Không đạt* | Tự động loại hồ sơ |
| Tuyển vượt số lượng của vị trí | Từ chối; tuyển đủ thì vị trí tự **Đã đóng** |
| Nộp hồ sơ vào vị trí đã đóng hoặc nộp trùng | Từ chối |
| Email / số điện thoại sai định dạng | Báo lỗi ngay khi lưu |
| CV không phải PDF/DOC/DOCX hoặc lớn hơn 5 MB | Từ chối |
| Xóa hồ sơ / ứng viên đã tuyển | Từ chối (giữ làm hồ sơ nhân sự) |
| Nhân viên xóa hồ sơ / ứng viên ngoài vị trí mình phụ trách | Từ chối |
| Đăng nhập sai 5 lần | Khóa tạm 120 giây |

---

## 9. Phím tắt

| Phím | Tác dụng |
|---|---|
| **Enter** | Đăng nhập (ở màn hình đăng nhập) |
| **F5** | Làm mới dữ liệu |
| **Ctrl + F** | Đưa con trỏ vào ô tìm kiếm (tab Ứng viên) |
| **Double-click** | Xem chi tiết dòng đang chọn |
| **Ctrl + Q** | Thoát ứng dụng |

---

## 10. Câu hỏi thường gặp

**Đăng nhập bằng nhân viên nhưng không thấy vị trí hay hồ sơ nào?**
Nhân viên chỉ thấy vị trí được giao. Nhờ Quản trị viên chọn bạn ở ô *Nhân viên phụ trách* trong tab Vị trí.

**Không đặt được lịch phỏng vấn cho một ứng viên?**
Kiểm tra giai đoạn của hồ sơ trong Pipeline: hồ sơ mới cần chuyển sang *Sàng lọc hồ sơ*, và vòng trước
phải được đánh giá *Đạt* rồi chuyển vòng.

**Nút "Chuyển vòng" báo lỗi chưa có kết quả Đạt?**
Nhập đánh giá *Đạt* cho buổi phỏng vấn của vòng hiện tại (tab Phỏng vấn) hoặc bấm **Đánh giá Đạt ✔** ở Pipeline.

**Xóa nhầm dữ liệu?**
Nhờ Quản trị viên vào tab **Quản trị → Sao lưu / Khôi phục** và khôi phục bản sao lưu gần nhất.

**Ứng viên vừa nộp qua cổng nhưng chưa thấy?**
Bấm **F5** để làm mới dữ liệu.

**CV của ứng viên lưu ở đâu, xem thế nào?**
CV được chép vào `data/cv/<mã ứng viên>` (ví dụ `data/cv/CAN012.pdf`). Chọn ứng viên ở tab Ứng viên rồi bấm
**Mở CV**, hoặc chọn hồ sơ ở tab Pipeline rồi bấm **📄 Mở CV ứng viên**. Báo "chưa có CV" nghĩa là ứng viên chưa
đính kèm: bấm **Chọn file…** ở tab Ứng viên rồi **Sửa**.

**Lấy việc làm từ API, gõ từ khóa khác nhau mà kết quả giống nhau?**
Đã sửa: API Remotive bỏ qua từ khóa, nên khi có từ khóa ứng dụng chuyển sang lấy từ Jobicy (lọc đúng từ khóa).
Dòng trạng thái ghi rõ nguồn, ví dụ *Nguồn: API Jobicy – từ khóa “marketing” · 20 tin tuyển dụng*.
