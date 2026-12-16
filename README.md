# ITC SmartApp

Cổng thông tin Khoa Công nghệ Thông tin — Dự án thực hành môn **MĐ501912 · Django Nâng Cao** (Bài 1 & Bài 2).

## Cấu trúc dự án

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
