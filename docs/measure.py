"""Run with manage.py shell, after seed_shop, on a local PostgreSQL database."""
from pathlib import Path

from django.db import connection, transaction
from django.test.utils import CaptureQueriesContext

from apps.catalog.models import Category, Product
from apps.catalog.services import search_products
from apps.orders.models import Order
from apps.orders import reports


def measure(fn):
    with CaptureQueriesContext(connection) as queries:
        result = fn()
    return len(queries), result


def read_orders(qs):
    return [(o.user.username, sorted((i.product.name, i.subtotal) for i in o.items.all()))
            for o in qs[:20]]


def read_products(qs):
    return [(p.name, p.category.name) for p in qs[:100]]


def compare(name, before, after):
    old, a = measure(before)
    new, b = measure(after)
    assert a == b
    return f"| {name} | {old} | {new} |"


rows = [
    compare("100 sản phẩm và danh mục", lambda: read_products(Product.objects.all()),
            lambda: read_products(Product.objects.with_category())),
    compare("20 đơn, khách và các dòng hàng", lambda: read_orders(Order.objects.all()),
            lambda: read_orders(Order.objects.for_display())),
    compare("Đếm sản phẩm theo danh mục",
            lambda: [(c.pk, c.products.count()) for c in Category.objects.order_by("pk")],
            lambda: [(c.pk, c.product_count) for c in reports.category_counts()]),
]
report_rows = []
for name in ["category_counts", "category_revenue", "top_customers", "stock_levels",
             "monthly_revenue", "best_sellers", "average_ratings", "discounted_revenue"]:
    count, result = measure(lambda: list(getattr(reports, name)()))
    assert count == 1
    report_rows.append(f"| `{name}` | {count} |")

category = Category.objects.first()
queries = [
    search_products(keyword="Nova"),
    search_products(category=category.pk, min_price=500000, max_price=1000000),
    Product.objects.active().in_stock().order_by("price")[:8],
    Product.objects.filter(tags__name="ITC · Mới"),
    Order.objects.with_total().filter(status="paid")[:5],
]
sql = "\n\n".join(f"```sql\n{query.query}\n```" for query in queries)
print(sql)
with transaction.atomic(), connection.cursor() as cursor:
    cursor.execute("CREATE TEMP TABLE perf_products ON COMMIT DROP AS SELECT * FROM catalog_product")
    cursor.execute("ANALYZE perf_products")
    plans = []
    for indexed in (False, True):
        if indexed:
            cursor.execute("CREATE INDEX perf_cat_price ON perf_products(category_id, price)")
        cursor.execute("EXPLAIN SELECT * FROM perf_products WHERE category_id=%s AND price <= %s",
                       [category.pk, 500000])
        plans.append("\n".join(row[0] for row in cursor.fetchall()))

Path("docs/perf.md").write_text(f"""# Đo truy vấn trên PostgreSQL

Chạy `python manage.py shell -c "exec(open('docs/measure.py', encoding='utf8').read())"` sau seed_shop.
CaptureQueriesContext đếm SQL khi đọc cùng dữ liệu và kiểm tra hai kết quả bằng nhau.
Số liệu dưới đây chỉ tính phần lấy dữ liệu. Trang đơn hàng thêm một COUNT phân trang,
tổng cộng 3 truy vấn khi đã có request.user, chưa tính middleware và phiên.

| Dữ liệu | Trước | Sau |
|---|---:|---:|
{chr(10).join(rows)}

select_related nối danh mục và khách hàng. Prefetch lấy toàn bộ dòng đơn cùng sản phẩm trong một truy vấn.
Count thay thế vòng lặp đếm theo từng danh mục.

| Báo cáo | Số truy vấn |
|---|---:|
{chr(10).join(report_rows)}

## Kế hoạch truy vấn trên bản sao tạm của catalog_product

Cùng điều kiện danh mục và giá ≤ 500.000 đồng. Không thay đổi chỉ mục của bảng thật.

Trước khi tạo chỉ mục

```text
{plans[0]}
```

Sau khi tạo chỉ mục (category_id, price)

```text
{plans[1]}
```

EXPLAIN cho biết kế hoạch và chi phí ước tính. Kết quả phụ thuộc phân bố dữ liệu.

## Năm truy vấn ORM trong shell

Các câu dưới đây do QuerySet.query hiển thị để đọc cấu trúc, không dùng làm SQL tham số hóa.

{sql}
""", encoding="utf8")
