# DEBUG LOG — Thực hành 7: Bug Hunt (Bài 1)

Tài liệu ghi nhận quy trình đọc lỗi, định vị, xác định nguyên nhân và cách khắc phục các lỗi thường gặp trong Django (theo Slide 62–63).

---

## 1. Sai tên template trong `render()`
- **Triệu chứng**: Trình duyệt và terminal báo lỗi `TemplateDoesNotExist` kèm danh sách đường dẫn Django đã tìm kiếm.
- **Nguyên nhân**: Tên file truyền vào `render(request, "...")` sai chính tả, thiếu tiền tố thư mục app (ví dụ `"notice_list.html"` thay vì `"notices/notice_list.html"`), hoặc chưa khai báo `DIRS` trong `TEMPLATES`.
- **Cách sửa**: Kiểm tra lại tên file thực tế trong `apps/<app>/templates/<app>/` hoặc `templates/`, đồng thời kiểm tra `TEMPLATES["DIRS"]` và `APP_DIRS = True` trong `config/settings/base.py`.

## 2. Thiếu `app_name` trong `urls.py`
- **Triệu chứng**: Lỗi `NoReverseMatch: 'notices' is not a registered namespace` khi template gọi `{% url 'notices:detail' pk %}` hoặc code gọi `reverse("notices:list")`.
- **Nguyên nhân**: Trong `apps/notices/urls.py` thiếu biến `app_name = "notices"` hoặc viết sai `name` của route.
- **Cách sửa**: Khai báo `app_name = "notices"` ở đầu `apps/notices/urls.py` và đối chiếu đúng `name` của từng `path()`.

## 3. Thiếu `"apps.notices"` trong `INSTALLED_APPS`
- **Triệu chứng**: Django không tìm thấy template của app (`TemplateDoesNotExist`), không hiển thị model `Notice` trong `/admin/`, hoặc `makemigrations notices` báo không tìm thấy app `'notices'`.
- **Nguyên nhân**: Quên thêm `"apps.notices"` vào danh sách `INSTALLED_APPS` trong `config/settings/base.py`, hoặc `name` trong `apps/notices/apps.py` chưa đổi thành `"apps.notices"`.
- **Cách sửa**: Thêm `"apps.notices"` vào `INSTALLED_APPS` và đảm bảo `NoticesConfig.name = "apps.notices"`.

## 4. Sai `DB_PASSWORD` trong `.env`
- **Triệu chứng**: Khi chạy `migrate` hoặc `runserver` gặp lỗi `OperationalError: connection failed: ... FATAL: password authentication failed for user "itc_user"`.
- **Nguyên nhân**: Giá trị `DB_PASSWORD` trong `.env` không khớp với mật khẩu của user `itc_user` trong PostgreSQL.
- **Cách sửa**: Cập nhật `DB_PASSWORD` trong `.env` cho đúng, hoặc đổi lại mật khẩu user trong PostgreSQL bằng lệnh `ALTER USER itc_user WITH PASSWORD '...';`.

## 5. Chưa chạy `migrate`
- **Triệu chứng**: Lỗi `django.db.utils.OperationalError` / `ProgrammingError: relation "notices_notice" does not exist` khi truy cập view hoặc trang admin.
- **Nguyên nhân**: Đã tạo model trong `models.py` nhưng chưa tạo hoặc chưa áp dụng migration vào PostgreSQL.
- **Cách sửa**: Chạy lần lượt:
  ```powershell
  python manage.py makemigrations
  python manage.py migrate
  ```

## 6. Dùng `.get()` với `pk` không tồn tại
- **Triệu chứng**: Truy cập `/notices/999/` gây lỗi `500 Internal Server Error` với ngoại lệ `Notice.DoesNotExist: Notice matching query does not exist.`.
- **Nguyên nhân**: Dùng `Notice.objects.get(pk=pk)` trực tiếp trong view mà không bắt ngoại lệ.
- **Cách sửa**: Thay bằng `get_object_or_404(Notice, pk=pk, is_published=True)` để trả về HTTP `404 Not Found` chuẩn xác khi bản ghi không tồn tại hoặc đang ẩn.

