from django.urls import path
from . import views

app_name = 'shopapp'

urlpatterns = [
    path('', views.shop_index, name='index'),
    path('products/', views.ProductsListView.as_view(), name='products'),
    path('products/create/', views.ProductCreateView.as_view(), name='product_create'),
    path('products/<int:pk>/',views.ProductDetailsView.as_view(), name="product-details"),
    path('products/<int:pk>/update/', views.ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/archive/', views.ProductDeleteView.as_view(), name='product_delete'),
    path('orders/', views.OrdersListView.as_view(), name='orders'),
    path('orders/<int:pk>/', views.OrderDetailsView.as_view(), name='order-details'),
    path('orders/create/', views.OrderCreateView.as_view(), name='create-order'),
    path('orders/<int:pk>/update/', views.OrderUpdateView.as_view(), name='order_update'),
    path('orders/<int:pk>/delete/', views.OrderDeleteView.as_view(), name='order_delete'),
]
