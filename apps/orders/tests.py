from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import RequestFactory, TestCase

from apps.catalog.models import Category, Product, Review
from apps.catalog.services import decrease_stock, search_products
from . import reports
from .models import Coupon, Order
from .services import place_order
from .views import order_list


class ShopTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("buyer")
        cls.other = get_user_model().objects.create_user("other")
        cls.cat = Category.objects.create(name="Audio", slug="audio")
        cls.a, cls.b = [
            Product.objects.create(name=name, slug=name, price=price, stock=3, category=cls.cat)
            for name, price in [("alpha", 100), ("beta", 200)]
        ]
        cls.coupon = Coupon.objects.create(code="TEN", percent=10)

    def test_profile_created(self):
        self.assertEqual(self.user.profile.user_id, self.user.pk)

    def test_chaining(self):
        Product.objects.filter(pk=self.b.pk).update(stock=0)
        with self.assertNumQueries(1):
            self.assertEqual(Product.objects.active().in_stock().with_category().get().category, self.cat)

    def test_combined_search(self):
        self.assertEqual(search_products("ALP", self.cat.pk, 100, 100).get(), self.a)
        self.assertFalse(search_products(max_price=0).exists())
        self.assertEqual(search_products("", "", "", "").count(), 2)

    def test_one_update(self):
        with self.assertNumQueries(1):
            decrease_stock(self.a.pk, 3)
        self.a.refresh_from_db()
        self.assertFalse(self.a.is_available())

    def test_invalid_quantity(self):
        for qty in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                decrease_stock(self.a.pk, qty)

    def test_success(self):
        order = place_order(self.user, {self.a.pk: 2, self.b.pk: 1})
        self.assertEqual(Order.objects.with_total().get().total, 400)
        self.assertEqual(order.products.count(), 2)
        self.a.refresh_from_db()
        self.assertEqual(self.a.stock, 1)
        with self.assertRaises(ProtectedError):
            self.a.delete()
        with self.assertRaises(ProtectedError):
            self.cat.delete()

    def test_insufficient_stock(self):
        with self.assertRaises(ValueError):
            place_order(self.user, {self.a.pk: 4})
        self.assertFalse(Order.objects.exists())

    def test_rollback_second_item(self):
        with self.assertRaises(ValueError):
            place_order(self.user, {self.a.pk: 1, self.b.pk: 4})
        self.a.refresh_from_db()
        self.assertEqual(self.a.stock, 3)
        self.assertFalse(Order.objects.exists())

    def test_inactive(self):
        Product.objects.update(is_active=False)
        self.assertFalse(search_products().exists())
        with self.assertRaises(ValueError):
            place_order(self.user, {self.a.pk: 1})

    def test_bad_coupon_and_empty_cart(self):
        for cart in ({}, {self.a.pk: 1}):
            with self.assertRaises(ValueError):
                place_order(self.user, cart, "INVALID")

    def test_snapshot(self):
        order = place_order(self.user, {self.a.pk: 2}, "TEN")
        Product.objects.update(price=999)
        Coupon.objects.update(percent=80)
        order.refresh_from_db()
        self.assertEqual(order.payable, 180)

    def test_rating_constraint(self):
        for rating in (0, 6):
            with self.assertRaises(IntegrityError), transaction.atomic():
                Review.objects.create(user=self.user, product=self.a, rating=rating)

    def test_reports(self):
        paid = place_order(self.user, {self.a.pk: 2}, "TEN")
        paid.status = "paid"
        paid.save()
        new = place_order(self.user, {self.b.pk: 1})
        Review.objects.create(product=self.a, user=self.user, rating=4)
        with self.assertNumQueries(1):
            self.assertEqual(reports.category_counts().get().product_count, 2)
        with self.assertNumQueries(1):
            self.assertEqual(list(reports.category_revenue())[0]["revenue"], 200)
        with self.assertNumQueries(1):
            buyer = list(reports.top_customers())[0]
            self.assertEqual((buyer.spent, buyer.last_order_id), (200, new.pk))
        with self.assertNumQueries(1):
            self.assertEqual(reports.stock_levels().get(pk=self.a.pk).level, "Sắp hết")
        with self.assertNumQueries(1):
            self.assertEqual(list(reports.monthly_revenue())[0]["revenue"], 200)
        with self.assertNumQueries(1):
            self.assertEqual(list(reports.best_sellers())[0]["sold"], 2)
        with self.assertNumQueries(1):
            self.assertEqual(reports.average_ratings().get(pk=self.a.pk).avg_rating, 4)
        with self.assertNumQueries(1):
            self.assertEqual(reports.discounted_revenue(), {"gross": 200, "net": 180})

    def test_order_view_queries_and_privacy(self):
        request = RequestFactory().get("/orders/")
        request.user = self.user
        place_order(self.other, {self.b.pk: 1})
        for _ in range(3):
            place_order(self.user, {self.a.pk: 1})
            with self.assertNumQueries(3):
                response = order_list(request)
            self.assertContains(response, "alpha")
            self.assertNotContains(response, "beta")
        self.assertEqual(self.client.get("/orders/").status_code, 302)

    def test_product_page(self):
        Product.objects.bulk_create([
            Product(name=f"alpha-{i}", slug=f"x{i}", price=i, category=self.cat) for i in range(9)
        ])
        with self.assertNumQueries(3):
            page = self.client.get("/products/?keyword=alpha")
        self.assertEqual(len(page.context["page"]), 8)
        self.assertContains(page, "keyword=alpha&amp;page=2")
        self.assertEqual(self.client.get(self.a.get_absolute_url()).status_code, 200)
        self.assertTrue(self.client.get("/products/?min_price=-1").context["form"].errors)
