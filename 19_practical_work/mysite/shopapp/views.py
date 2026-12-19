import logging
from django.shortcuts import render, redirect, get_object_or_404, reverse
from .models import Product, Order
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from .forms import ProductForm, OrderForm
from django.urls import reverse_lazy
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import PermissionDenied
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView
from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.syndication.views import Feed

from .serializers import ProductSerializer, OrderSerializer

log = logging.getLogger(__name__)

class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [
        SearchFilter,
        DjangoFilterBackend,
        OrderingFilter,
    ]
    search_fields = ['name', 'description']
    filterset_fields = ['name', 'price', 'description', 'discount', 'archived']
    ordering_fields = ['name', 'price', 'discount']


class OrderViewSet(ModelViewSet):
    queryset = Order.objects.select_related('user').prefetch_related('products')
    serializer_class = OrderSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['delivery_address', 'promo_code', 'created_at', 'user']
    ordering_fields = ['created_at', 'delivery_address']
    ordering = ['created_at']


def shop_index(request):
    return render(request, 'shopapp/index.html')

class ProductDetailsView(DetailView):
   template_name = 'shopapp/product_details.html'
#   model = Product
   queryset = Product.objects.prefetch_related('images')
   context_object_name = 'product'
   
class ProductsListView(ListView):
    template_name = 'shopapp/product_list.html'
    context_object_name = 'products'
    queryset = Product.objects.filter(archived=False)

class ProductCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Product
    fields = "name", "price", "description", "discount", "preview"
    success_url = reverse_lazy('shopapp:products')
    permission_required = 'shopapp.add_product'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class ProductUpdateView(LoginRequiredMixin, UpdateView):
    model = Product
    fields = "name", "price", "description", "discount", "preview"
    template_name_suffix = '_update_form'

    def dispatch(self, request, *args, **kwargs):
        product = self.get_object()
        if not request.user.is_superuser:
            has_perm = request.user.has_perm('shopapp.change_product')
            is_owner = product.created_by == request.user
            if not (has_perm and is_owner):
                raise PermissionDenied()
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse(
            'shopapp:product-details',
            kwargs={'pk': self.object.pk},
        )

class ProductDeleteView(DeleteView):
    model = Product
    success_url = reverse_lazy('shopapp:products')

    def form_valid (self , form):
        success_url = self.get_success_url()
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(success_url)

class OrdersListView(ListView):
    model = Order
    queryset = (
        Order.objects
        .select_related('user')
        .prefetch_related('products')
    )

class OrderDetailsView(DetailView):
    model = Order
    queryset = (
        Order.objects
        .select_related('user')
        .prefetch_related('products')
    )

class OrderCreateView(CreateView):
    model = Order
    fields = ['delivery_address', 'promo_code', 'user', 'products']
    template_name = 'shopapp/order_form.html'

    def get_success_url(self):
        return reverse('shopapp:order-details', kwargs={'pk': self.object.pk})

class OrderUpdateView(UpdateView):
    model = Order
    fields = ['delivery_address', 'promo_code', 'user', 'products']
    template_name = 'shopapp/order_update_form.html'

    def get_success_url(self):
        return reverse('shopapp:order-details', kwargs={'pk': self.object.pk})

class OrderDeleteView(DeleteView):
    model = Order
    success_url = reverse_lazy('shopapp:orders')


class LatestProductsFeed(Feed):
    title = "Latest products"
    description = "Latest products feed"
    link = "/products/latest/feed/"

    def items(self):
        return Product.objects.filter(archived=False).order_by('-created_at')[:5]

    def item_title(self, item):
        return item.name

    def item_description(self, item):
        return item.description


