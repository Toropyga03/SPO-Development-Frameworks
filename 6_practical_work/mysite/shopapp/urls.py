from django.urls import path
from . import views

app_name = 'shopapp'

urlpatterns = [
    path('', views.shop_index, name='index'),
    path('products/', views.products_list, name='products'),
    path('products/create/', views.create_product, name='create-product'),
    path('orders/', views.orders_list, name='orders'),
    path('orders/create/', views.create_order, name='create-order'),
]
