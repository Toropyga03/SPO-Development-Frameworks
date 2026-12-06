from django.shortcuts import render, redirect
from .models import Product, Order
from django.http import HttpRequest, HttpResponse
from .forms import ProductForm, OrderForm
from django.urls import reverse

def shop_index(request):
    return render(request, 'shopapp/index.html')

def products_list(request):
    products = Product.objects.all()
    return render(request, 'shopapp/products.html', {'products': products})

def create_product(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            url = reverse('shopapp:products')
            return redirect(url)
    else:
        form = ProductForm()
    context = {'form': form}
    return render(request, 'shopapp/create-product.html', context=context)

def orders_list(request):
    orders = Order.objects.select_related('user').prefetch_related('products').all()
    return render(request, 'shopapp/orders.html', {'orders': orders})


def create_order(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            order.products.set(form.cleaned_data['products'])
            url = reverse('shopapp:orders')
            return redirect(url)
    else:
        form = OrderForm()
    context = {'form': form}
    return render(request, 'shopapp/create-order.html', context=context)
