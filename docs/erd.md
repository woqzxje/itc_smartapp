# Mô hình cửa hàng ITC

Bảy model nghiệp vụ liên kết User của Django. Coupon là phần mở rộng sau bài học.

```mermaid
erDiagram
    User ||--|| Profile : "1-1"
    User ||--o{ Order : "đặt"
    Category ||--o{ Product : "phân loại"
    Product }o--o{ Tag : "catalog_product_tags"
    Product ||--o{ Review : "nhận"
    User ||--o{ Review : "viết"
    Order ||--|{ OrderItem : "gồm"
    Product ||--o{ OrderItem : "được mua"
    Coupon |o--o{ Order : "giảm giá"
    OrderItem {
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
    }
    Order {
        int user_id FK
        int coupon_id FK
        int discount_percent
        string status
    }
    Product {
        int category_id FK
        string slug UK
        decimal price
        int stock
    }
```

Các cạnh một nhánh biểu diễn 1–N. Order và Product là N–N qua OrderItem. Product và Tag là N–N qua bảng tự tạo. Đơn lưu giá tại thời điểm mua và tỷ lệ giảm để các lần đổi giá sau này không ảnh hưởng báo cáo.

1. Mỗi danh mục có bao nhiêu sản phẩm?
2. Mười sản phẩm nào bán được nhiều nhất?
3. Sản phẩm nào sắp hết hàng?
4. Năm khách chi nhiều nhất là ai và đơn gần nhất của họ là đơn nào?
5. Doanh thu theo tháng trước và sau giảm giá là bao nhiêu?
