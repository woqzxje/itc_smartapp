from datetime import datetime, timedelta, timezone
from random import Random
from time import perf_counter

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import Profile
from apps.catalog.models import Category, Product, Review, Tag
from apps.orders.models import Coupon, Order, OrderItem

CATEGORIES = ["Bàn phím", "Chuột", "Màn hình", "Tai nghe", "Laptop", "Webcam",
              "Loa", "Máy tính bảng", "Ổ cứng", "Máy in"]
TAGS = ["Mới", "Văn phòng", "Học tập", "Bán chạy", "Cao cấp",
        "Phổ thông", "Công nghệ", "Sáng tạo", "Tiện dụng", "Quà tặng"]
User = get_user_model()


class Command(BaseCommand):
    help = "Tạo dữ liệu mẫu ITC với tiền tố itc-demo- và tài khoản không thể đăng nhập."

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Tạo lại bộ dữ liệu mẫu")
        parser.add_argument("--small", action="store_true", help="Quy mô Lab 7")

    @transaction.atomic
    def handle(self, *args, **options):
        from faker import Faker
        start = perf_counter()
        rng = Random(501912)
        fake = Faker("vi_VN")
        fake.seed_instance(501912)
        nc, np, nu, no, nr = (5, 200, 20, 100, 0) if options["small"] else (10, 500, 30, 300, 600)
        users = User.objects.filter(username__in=[f"itc-demo-{i}" for i in range(30)], email__endswith="@itc.invalid")
        cats = Category.objects.filter(slug__in=[f"itc-demo-cat-{i}" for i in range(10)])
        products = Product.objects.filter(slug__in=[f"itc-demo-{i+1}" for i in range(500)])
        tags = Tag.objects.filter(name__in=[f"ITC · {name}" for name in TAGS])
        orders = Order.objects.filter(user__in=users)
        reviews = Review.objects.filter(user__in=users, product__in=products)
        coupon = Coupon.objects.filter(code="ITC-DEMO-10")
        counts = [q.count() for q in (cats, products, users, orders, reviews, tags, coupon)]
        if any(counts):
            if counts != [nc, np, nu, no, nr, 10, 1] and not options["clear"]:
                raise CommandError("Bộ mẫu khác quy mô hoặc chưa đầy đủ. Kiểm tra trước khi dùng --clear.")
            if not options["clear"]:
                self.stdout.write(f"Đã có bộ mẫu {counts}, không tạo trùng.")
                return
            if counts not in ([10, 500, 30, 300, 600, 10, 1], [5, 200, 20, 100, 0, 10, 1]):
                raise CommandError("Bộ mẫu đã thay đổi, dừng để bảo vệ dữ liệu.")
            if users.exclude(password="!").exists() or users.filter(is_staff=True).exists():
                raise CommandError("Có tài khoản thật trong nhóm mẫu.")
            if (OrderItem.objects.filter(order__in=orders).exclude(product__in=products).exists()
                    or Review.objects.filter(product__in=products).exclude(user__in=users).exists()
                    or Review.objects.filter(user__in=users).exclude(product__in=products).exists()
                    or Product.objects.filter(tags__in=tags).exclude(pk__in=products).exists()):
                raise CommandError("Dữ liệu mẫu liên kết với dữ liệu khác.")
            orders.delete()
            reviews.delete()
            products.delete()
            tags.delete()
            cats.delete()
            users.delete()
            coupon.delete()

        categories = Category.objects.bulk_create([
            Category(name=name, slug=f"itc-demo-cat-{i}") for i, name in enumerate(CATEGORIES[:nc])
        ])
        labels = Tag.objects.bulk_create([Tag(name=f"ITC · {name}") for name in TAGS])
        goods = Product.objects.bulk_create([
            Product(name=f"{categories[i % nc].name} {rng.choice(['Nova', 'Atlas', 'Aero', 'Pulse'])} {i+1:03}",
                    slug=f"itc-demo-{i+1}", category=categories[i % nc], stock=rng.randrange(80),
                    price=rng.randrange(5, 500) * 10000, note=fake.sentence())
            for i in range(np)
        ], batch_size=100)
        for product in goods:
            product.tags.set(rng.sample(labels, rng.randint(1, 3)))

        customers = User.objects.bulk_create([
            User(username=f"itc-demo-{i}", email=f"demo{i}@itc.invalid", password="!",
                 first_name=fake.first_name(), last_name=fake.last_name()) for i in range(nu)
        ])
        Profile.objects.bulk_create([Profile(user=u, address=fake.address()) for u in customers])
        promo = Coupon.objects.create(code="ITC-DEMO-10", percent=10)
        purchases = Order.objects.bulk_create([
            Order(user=rng.choice(customers), status="paid" if i % 5 else "new",
                  coupon=promo if i % 3 == 0 else None, discount_percent=0 if i % 3 else 10)
            for i in range(no)
        ], batch_size=100)
        lines = []
        for i, purchase in enumerate(purchases):
            purchase.created_at = datetime(2025, 1, 1, tzinfo=timezone.utc) + timedelta(days=i)
            for product in rng.sample(goods, rng.randint(1, 4)):
                lines.append(OrderItem(order=purchase, product=product, quantity=rng.randint(1, 3),
                                       unit_price=product.price))
        Order.objects.bulk_update(purchases, ["created_at"], batch_size=100)
        OrderItem.objects.bulk_create(lines, batch_size=100)
        Review.objects.bulk_create([
            Review(user=customers[k // np], product=goods[k % np], rating=rng.randint(1, 5))
            for k in rng.sample(range(nu * np), nr)
        ], batch_size=100)
        self.stdout.write(f"{nc} danh mục, 10 thẻ, {np} sản phẩm, {nu} khách, {no} đơn, "
                          f"{len(lines)} dòng, {nr} đánh giá trong {perf_counter()-start:.2f}s")
