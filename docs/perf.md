# Đo truy vấn trên PostgreSQL

Chạy `python manage.py shell -c "exec(open('docs/measure.py', encoding='utf8').read())"` sau seed_shop.
CaptureQueriesContext đếm SQL khi đọc cùng dữ liệu và kiểm tra hai kết quả bằng nhau.
Số liệu dưới đây chỉ tính phần lấy dữ liệu. Trang đơn hàng thêm một COUNT phân trang,
tổng cộng 3 truy vấn khi đã có request.user, chưa tính middleware và phiên.

| Dữ liệu | Trước | Sau |
|---|---:|---:|
| 100 sản phẩm và danh mục | 101 | 1 |
| 20 đơn, khách và các dòng hàng | 87 | 2 |
| Đếm sản phẩm theo danh mục | 11 | 1 |

select_related nối danh mục và khách hàng. Prefetch lấy toàn bộ dòng đơn cùng sản phẩm trong một truy vấn.
Count thay thế vòng lặp đếm theo từng danh mục.

| Báo cáo | Số truy vấn |
|---|---:|
| `category_counts` | 1 |
| `category_revenue` | 1 |
| `top_customers` | 1 |
| `stock_levels` | 1 |
| `monthly_revenue` | 1 |
| `best_sellers` | 1 |
| `average_ratings` | 1 |
| `discounted_revenue` | 1 |

## Kế hoạch truy vấn trên bản sao tạm của catalog_product

Cùng điều kiện danh mục và giá ≤ 500.000 đồng. Không thay đổi chỉ mục của bảng thật.

Trước khi tạo chỉ mục

```text
Seq Scan on perf_products  (cost=0.00..23.50 rows=6 width=105)
  Filter: ((price <= '500000'::numeric) AND (category_id = 1))
```

Sau khi tạo chỉ mục (category_id, price)

```text
Bitmap Heap Scan on perf_products  (cost=4.33..17.40 rows=6 width=105)
  Recheck Cond: ((category_id = 1) AND (price <= '500000'::numeric))
  ->  Bitmap Index Scan on perf_cat_price  (cost=0.00..4.33 rows=6 width=0)
        Index Cond: ((category_id = 1) AND (price <= '500000'::numeric))
```

EXPLAIN cho biết kế hoạch và chi phí ước tính. Kết quả phụ thuộc phân bố dữ liệu.

## Năm truy vấn ORM trong shell

Các câu dưới đây do QuerySet.query hiển thị để đọc cấu trúc, không dùng làm SQL tham số hóa.

```sql
SELECT "catalog_product"."id", "catalog_product"."created_at", "catalog_product"."updated_at", "catalog_product"."category_id", "catalog_product"."name", "catalog_product"."slug", "catalog_product"."price", "catalog_product"."stock", "catalog_product"."note", "catalog_product"."is_active", "catalog_category"."id", "catalog_category"."created_at", "catalog_category"."updated_at", "catalog_category"."name", "catalog_category"."slug" FROM "catalog_product" INNER JOIN "catalog_category" ON ("catalog_product"."category_id" = "catalog_category"."id") WHERE ("catalog_product"."is_active" AND (UPPER("catalog_product"."name"::text) LIKE UPPER(%Nova%) OR UPPER("catalog_product"."note"::text) LIKE UPPER(%Nova%))) ORDER BY "catalog_product"."name" ASC, "catalog_product"."id" ASC
```

```sql
SELECT "catalog_product"."id", "catalog_product"."created_at", "catalog_product"."updated_at", "catalog_product"."category_id", "catalog_product"."name", "catalog_product"."slug", "catalog_product"."price", "catalog_product"."stock", "catalog_product"."note", "catalog_product"."is_active", "catalog_category"."id", "catalog_category"."created_at", "catalog_category"."updated_at", "catalog_category"."name", "catalog_category"."slug" FROM "catalog_product" INNER JOIN "catalog_category" ON ("catalog_product"."category_id" = "catalog_category"."id") WHERE ("catalog_product"."is_active" AND "catalog_product"."category_id" = 1 AND "catalog_product"."price" >= 500000 AND "catalog_product"."price" <= 1000000) ORDER BY "catalog_product"."name" ASC, "catalog_product"."id" ASC
```

```sql
SELECT "catalog_product"."id", "catalog_product"."created_at", "catalog_product"."updated_at", "catalog_product"."category_id", "catalog_product"."name", "catalog_product"."slug", "catalog_product"."price", "catalog_product"."stock", "catalog_product"."note", "catalog_product"."is_active" FROM "catalog_product" WHERE ("catalog_product"."is_active" AND "catalog_product"."stock" > 0) ORDER BY "catalog_product"."price" ASC LIMIT 8
```

```sql
SELECT "catalog_product"."id", "catalog_product"."created_at", "catalog_product"."updated_at", "catalog_product"."category_id", "catalog_product"."name", "catalog_product"."slug", "catalog_product"."price", "catalog_product"."stock", "catalog_product"."note", "catalog_product"."is_active" FROM "catalog_product" INNER JOIN "catalog_product_tags" ON ("catalog_product"."id" = "catalog_product_tags"."product_id") INNER JOIN "catalog_tag" ON ("catalog_product_tags"."tag_id" = "catalog_tag"."id") WHERE "catalog_tag"."name" = ITC · Mới ORDER BY "catalog_product"."name" ASC, "catalog_product"."id" ASC
```

```sql
SELECT "orders_order"."id", "orders_order"."created_at", "orders_order"."updated_at", "orders_order"."user_id", "orders_order"."status", "orders_order"."coupon_id", "orders_order"."discount_percent", COALESCE(SUM(("orders_orderitem"."quantity" * "orders_orderitem"."unit_price")), 0) AS "total" FROM "orders_order" LEFT OUTER JOIN "orders_orderitem" ON ("orders_order"."id" = "orders_orderitem"."order_id") WHERE "orders_order"."status" = paid GROUP BY "orders_order"."id" LIMIT 5
```
