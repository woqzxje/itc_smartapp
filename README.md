# ITC SmartApp

Cổng thông tin Khoa Công nghệ Thông tin — Dự án thực hành xuyên suốt môn **MĐ501912 · Django Nâng Cao**.

## Cấu trúc dự án

```text
itc_smartapp/
├─ config/
│  ├─ settings/          # Tách cấu hình theo môi trường: base.py, dev.py, prod.py
│  ├─ urls.py            # URLconf gốc (admin, core, notices, __debug__)
│  ├─ wsgi.py
│  └─ asgi.py
├─ apps/
│  ├─ core/              # Trang chủ và các trang chung
│  └─ notices/           # Quản lý và hiển thị thông báo
├─ templates/            # Layout dùng chung (base.html, includes/)
├─ static/               # CSS, JS, hình ảnh dùng chung
├─ requirements/         # base.txt, dev.txt, prod.txt
├─ .env.example          # Mẫu biến môi trường
├─ DEBUG_LOG.md          # Nhật ký gỡ lỗi (Lab 7)
└─ manage.py
```

## Yêu cầu hệ thống

- Python 3.12+
- PostgreSQL 15+ (đang chạy ở cổng `5432`)

## Hướng dẫn cài đặt và chạy (Development)

1. **Tạo và kích hoạt môi trường ảo**:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. **Cài đặt thư viện**:
   ```powershell
   pip install -r requirements/dev.txt
   ```

3. **Tạo database & user trên PostgreSQL** (bằng `psql` hoặc pgAdmin 4):
   ```sql
   CREATE DATABASE itc_smartapp;
   CREATE USER itc_user WITH PASSWORD 'doi_mat_khau';
   ALTER DATABASE itc_smartapp OWNER TO itc_user;
   GRANT ALL PRIVILEGES ON DATABASE itc_smartapp TO itc_user;
   ```

4. **Cấu hình biến môi trường `.env`**:
   ```powershell
   Copy-Item .env.example .env
   ```
   Cập nhật `SECRET_KEY` và thông số kết nối `DB_*` trong `.env`.

5. **Migrate, tạo tài khoản admin và chạy server**:
   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

6. **Kiểm tra & chạy test**:
   ```powershell
   python manage.py check
   python manage.py test
   ```

## Các đường dẫn chính

- Trang chủ: `http://127.0.0.1:8000/`
- Danh sách thông báo: `http://127.0.0.1:8000/notices/`
- Chi tiết thông báo: `http://127.0.0.1:8000/notices/<id>/`
- Trang quản trị: `http://127.0.0.1:8000/admin/`

