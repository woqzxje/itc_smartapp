from django import forms
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
from .models import Category, Product
from .services import search_products


class SearchForm(forms.Form):
    keyword = forms.CharField(required=False, label="Từ khóa", max_length=200)
    category = forms.IntegerField(required=False, min_value=1, widget=forms.Select, label="Danh mục")
    min_price = forms.IntegerField(required=False, min_value=0, max_value=999999999999, label="Giá từ")
    max_price = forms.IntegerField(required=False, min_value=0, max_value=999999999999, label="Giá đến")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].widget.choices = [
            ("", "Tất cả"), *Category.objects.values_list("pk", "name")
        ]
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean(self):
        data = super().clean()
        low, high = data.get("min_price"), data.get("max_price")
        if low is not None and high is not None and low > high:
            raise forms.ValidationError("Giá tối thiểu phải nhỏ hơn hoặc bằng giá tối đa.")
        return data


def product_list(request):
    form = SearchForm(request.GET)
    products = search_products(**form.cleaned_data) if form.is_valid() else Product.objects.none()
    page = Paginator(products, 8).get_page(request.GET.get("page"))
    return render(request, "catalog/list.html", {"form": form, "page": page})


def detail(request, slug):
    product = get_object_or_404(Product.objects.active().with_category(), slug=slug)
    return render(request, "catalog/detail.html", {"product": product})
