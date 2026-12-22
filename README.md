# ITC SmartApp

Cổng thông tin Khoa Công nghệ Thông tin — Dự án thực hành môn **MĐ501912 · Django Nâng Cao** (Bài 1, Bài 2 và Bài 3).

## Cấu trúc dự án sau Bài 2

```text
itc_smartapp/
├─ config/
│  ├─ settings/          # base.py, dev.py, test.py, prod.py
│  ├─ urls.py            # URLconf gốc (admin, core, accounts, notices, dashboard)
│  ├─ wsgi.py
│  └─ asgi.py
├─ apps/
│  ├─ core/              # Dùng chung: TimeStampedModel, PageTitleMixin, context_processors
│  ├─ accounts/          # Đăng nhập, đăng xuất
│  ├─ notices/           # Module hoá: models/, views/, services.py, validators.py
│  └─ dashboard/         # Thống kê tổng quan (yêu cầu đăng nhập)
├─ templates/            # base.html, includes/ (css, navbar, footer, scripts)
├─ static/               # css/, js/, img/
├─ media/                # Ảnh bìa upload (không commit)
├─ requirements/         # base.txt, dev.txt, prod.txt
├─ .env.example          # Mẫu biến môi trường
├─ DEBUG_LOG.md          # Nhật ký gỡ lỗi
└─ manage.py
```

## Sơ đồ phụ thuộc giữa các App (một chiều)

```text
dashboard  ──▶  notices  ──▶  core
    │                          ▲
    └──────▶   accounts  ──────┘
```

- `core`: tầng nền dùng chung, không import từ app khác.
- `notices`, `accounts`: chỉ phụ thuộc vào `core`.
- `dashboard`: tổng hợp dữ liệu từ `notices` (`services.py`), `accounts`, và `core`.

## Hướng dẫn cài đặt và chạy

1. **Tạo và kích hoạt môi trường ảo**:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. **Cài đặt thư viện**:
   ```powershell
   pip install -r requirements/dev.txt
   ```

3. **Cấu hình `.env` & PostgreSQL**:
   ```powershell
   Copy-Item .env.example .env
   ```
   Tạo database `itc_smartapp`, user `itc_user` trong PostgreSQL và cập nhật `.env`.

4. **Migrate, tạo superuser và chạy server**:
   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

5. **Kiểm tra, chạy test và gom static (Production)**:
   ```powershell
   python manage.py check
   python manage.py test --settings=config.settings.test
   python manage.py check --deploy --settings=config.settings.prod
   python manage.py collectstatic --noinput --settings=config.settings.prod
   ```
## Đối chiếu thực hành Bài 1 và 2

### Cấu trúc trước khi tách module (commit 12f9cb6)

```text
itc_smartapp/
├── apps/
│   ├── core/       (views.py, urls.py, templates/core/)
│   └── notices/    (models.py, views.py, admin.py, urls.py, templates/notices/)
├── config/settings/ (base.py, dev.py, prod.py)
├── static/css/
├── templates/      (base.html, includes/navbar.html, includes/footer.html)
└── manage.py
```

| Vấn đề trước Bài 2 | Cải thiện | Cách kiểm tra |
|---|---|---|
| View tự lọc thông báo, dễ lặp điều kiện khi thêm dashboard | Cả hai trang gọi get_public_notices() | Thông báo nháp không xuất hiện trên hai trang |
| Model và view tập trung trong hai tệp, khó mở rộng theo nghiệp vụ | Tách models/, views/, services.py và validators.py | Import Notice từ apps.notices.models, kiểm tra migration |
| Chưa có cấu hình riêng cho kiểm thử | test.py dùng SQLite trong bộ nhớ và email cục bộ | Chạy test mà không ghi vào PostgreSQL |

Sơ đồ phía trên mô tả chức năng. Dashboard đọc tài khoản qua get_user_model() của Django và dùng trang đăng nhập của accounts qua URL, không import trực tiếp accounts.

### So sánh cách viết danh sách thông báo

| Tiêu chí | FBV ở 12f9cb6 | ListView hiện tại |
|---|---|---|
| Luồng xử lý | notice_list(request) tự truy vấn và gọi render | as_view() xử lý GET, get_queryset() gọi service |
| Dữ liệu template | Truyền từ điển với khóa notices | Đặt context_object_name là notices |
| Mở rộng | Dễ theo dõi với luồng ngắn, tự thêm phân trang | Có paginate_by và dùng chung PageTitleMixin |

Cả hai giữ URL /notices/ và chỉ trả thông báo công khai. Trang chi tiết vẫn dùng FBV vì chỉ cần truy vấn một bản ghi và trả 404 nếu không hợp lệ.

### Minh chứng thực hành

- [Trang chào mừng tái hiện từ commit 44252e0](docs/evidence/welcome.png), [trang chủ](docs/evidence/home.png), [chi tiết](docs/evidence/detail.png), [đăng nhập](docs/evidence/login.png).
- Danh sách có [1 cột ở 390 px](docs/evidence/mobile.png), [2 cột ở 820 px](docs/evidence/tablet.png), [3 cột ở 1366 px](docs/evidence/desktop.png). Chrome chạy với viewport mô phỏng, đã ẩn thanh debug khi chụp.
- [Admin sau khi tải ảnh](docs/evidence/admin.png), [dashboard](docs/evidence/dashboard.png), [dashboard di động](docs/evidence/dashboard-mobile.png) dùng tài khoản demo và SQLite tạm để bảo vệ tài khoản thật.
- [Các bảng PostgreSQL](docs/evidence/postgres.png) và [check --deploy](docs/evidence/deploy.png) là ảnh hiển thị đầu ra lệnh qua HTML. Không có bản chụp cảnh báo ban đầu để so sánh.
- [Nhật ký gỡ lỗi](DEBUG_LOG.md) ghi sáu tình huống. Việc trao đổi bài giữa hai sinh viên cần được xác nhận riêng.

Để minh họa trên máy mới, tạo 3 thông báo công khai trong /admin/ và chọn ảnh ở docs/samples/ theo thứ tự lịch thi, đăng ký học phần và hội thảo AI. Thêm một bản nháp để kiểm tra quyền xem. Tệp tải lên được lưu riêng trong media/. Các giá trị SMTP mẫu cần thay bằng cấu hình thực tế trước khi gửi thư.
## Bài 3 · Django ORM nâng cao

Nhánh `bai3` bổ sung catalog và orders, mở rộng accounts với Profile. Dùng Python 3.12 và PostgreSQL. Sau khi cấu hình như phần cài đặt, chạy trong môi trường ảo tại thư mục chứa manage.py.

```powershell
python -m pip install -r requirements/dev.txt
python manage.py migrate
python manage.py seed_shop
python manage.py test --settings=config.settings.test
python manage.py runserver
```

- [Sơ đồ ERD và năm câu hỏi](docs/erd.md) mô tả quan hệ, bảng trung gian và mã giảm giá.
- [Danh sách sản phẩm](docs/evidence/products.png) ở /products/ lọc theo từ khóa, danh mục và khoảng giá, 8 sản phẩm mỗi trang. Nhấn tên để xem chi tiết.
- [Đơn hàng](docs/evidence/orders.png) ở /orders/ yêu cầu đăng nhập. Nhân viên xem mọi đơn, khách chỉ thấy đơn của mình. Hai ảnh Bài 3 chụp HTML do view kết xuất bằng RequestFactory với dữ liệu mẫu, dùng vai trò nhân viên mô phỏng cho trang đơn hàng.
- [Kết quả đo và năm câu SQL](docs/perf.md) do [script đo](docs/measure.py) tạo. Mỗi báo cáo trong [reports.py](apps/orders/reports.py) chạy một truy vấn. Top khách và doanh thu danh mục, tháng tính tổng trước giảm của đơn đã thanh toán. discounted_revenue trả tổng trước và sau giảm. Đơn gần nhất tính mọi trạng thái.
- [Dịch vụ đặt hàng](apps/orders/services.py) nhận giỏ hàng dạng từ điển khóa chính sản phẩm và số lượng nguyên dương. Hàm khóa từng sản phẩm theo thứ tự, trừ tồn bằng F và hoàn tác toàn đơn nếu lỗi. Khi đặt hàng hãy dùng service để đảm bảo tồn kho. Chỉnh trực tiếp dòng hàng trong admin không tự điều chỉnh kho.

### Dữ liệu và kiểm tra lại

| Chế độ seed_shop | Danh mục | Thẻ | Sản phẩm | Khách kèm Profile | Đơn | Đánh giá |
|---|---:|---:|---:|---:|---:|---:|
| --small (Lab 7) | 5 | 10 | 200 | 20 | 100 | 0 |
| Mặc định (Lab 9) | 10 | 10 | 500 | 30 | 300 | 600 |

Faker dùng seed 501912. Mỗi sản phẩm có 1–3 thẻ, mỗi đơn có 1–4 dòng. Tài khoản mẫu không có mật khẩu sử dụng được. Dùng tài khoản quản trị của bạn để xem toàn bộ đơn. Bộ mẫu là lịch sử giả lập, tồn kho là số dư tại thời điểm khởi tạo.

Chạy lại lệnh cùng quy mô sẽ giữ dữ liệu. Chỉ trên cơ sở dữ liệu thực hành, dùng `python manage.py seed_shop --clear` để xóa và tạo lại bộ mẫu, thêm `--small` nếu cần chuyển về quy mô Lab 7. Không dùng tên dành riêng itc-demo-, thẻ ITC · và mã ITC-DEMO-10 cho dữ liệu thật. Lệnh từ chối xóa nếu số lượng không khớp hoặc phát hiện liên kết ngoài bộ mẫu.

Đã kiểm tra migration từ đầu trên SQLite tạm, bao gồm hai sản phẩm trùng tên chưa có slug. Migration điền a và a-2 trước khi áp dụng unique. PostgreSQL dùng migration tăng dần để giữ dữ liệu Bài 1–2. Thử tạo đơn ba sản phẩm trong shell trên dữ liệu tạm, kiểm tra cả quan hệ xuôi, ngược và tổng tiền. Hai lần tạo lại bộ lớn đều có 739 dòng đơn và cùng doanh thu.

Ví dụ đọc dữ liệu trong `python manage.py shell`:

```python
from apps.catalog.models import Category, Product
from apps.orders.models import Order
from apps.orders import reports

category = Category.objects.first()
print(category.products.count(), Product.objects.filter(category__name=category.name).count())
print(Product.objects.active().in_stock().with_category().first().category)
order = Order.objects.with_total().first()
print(order.products.all(), order.total, order.payable)
print(reports.discounted_revenue())
```
