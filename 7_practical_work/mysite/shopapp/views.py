from django.shortcuts import render, redirect, get_object_or_404, reverse
from .models import Product, Order
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from .forms import ProductForm, OrderForm
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView

def shop_index(request):
    return render(request, 'shopapp/index.html')

class ProductDetailsView(DetailView):
   template_name = 'shopapp/product_details.html'
   model = Product
   context_object_name = 'product'
   
class ProductsListView(ListView):
    template_name = 'shopapp/product_list.html'
    context_object_name = 'products'
    queryset = Product.objects.filter(archived=False)

class ProductCreateView(CreateView):
    model = Product
    fields = "name", "price", "description", "discount"
    success_url = reverse_lazy('shopapp:products')

class ProductUpdateView(UpdateView):
    model = Product
    fields = "name","price", "description", "discount"
    template_name_suffix='_update_form'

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


