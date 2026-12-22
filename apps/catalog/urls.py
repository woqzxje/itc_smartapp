from django.urls import path
from . import views

app_name = "catalog"
urlpatterns = [
    path("", views.product_list, name="list"),
    path("<slug:slug>/", views.detail, name="detail"),
]
