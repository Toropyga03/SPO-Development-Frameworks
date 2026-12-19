import csv
from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import path
from django.contrib.auth.models import User

from .models import Product, Order, ProductImage
from .forms import OrderImportForm
from .admin_mixins import ExportAsCSVMixin

class OrderInline(admin.TabularInline):
    model = Product.orders.through

class ProductInline(admin.StackedInline):
    model = ProductImage

@admin.action(description='Mark selected products as not archived')
def mark_as_active(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=False)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):
    actions = [
       mark_as_active,
       'export_as_csv',
       ]
    inlines = [OrderInline,
               ProductInline,
               ]
    list_display = ('pk', 'name', 'description', 'price', 'discount', 'archived')
    list_display_links = ('pk','name')
    search_fields = ('name', 'description', 'price')
    fieldsets = [
       (None, {
          'fields': ('name', 'description')
       }),
       ('Price options', {
           'fields': ('price', 'discount'),
          'classes': ('wide','collapse'),
       }),
       ('Images', {
           'fields': ('preview',),
       }),
       ('Extra options', {
           'fields': ('archived',),
           'classes': ('collapse',),
           'description': 'Extra options. Field "archived" is for archiving purposes.',
       }),
    ]

    def description(self) -> str:
        if len(self.description) > 50:
            return self.description
        return self.description[:50] + "..."

#admin.site.register(Product, ProductAdmin)
#admin.site.register(Order)

class ProductInline(admin.TabularInline):
    model = Order.products.through


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    inlines = [ProductInline]
    list_display = ('delivery_address', 'promo_code', 'created_at', 'user_verbose')
    change_list_template = 'shopapp/admin/orders_changelist.html'

    def get_queryset(self, request):
        return Order.objects.select_related('user').prefetch_related('products')

    def user_verbose(self, obj: Order) -> str:
        return obj.user.first_name or obj.user.username

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                'import_csv/',
                self.admin_site.admin_view(self.import_csv_view),
                name='import_csv',
            ),
        ]
        return custom_urls + urls

    def import_csv_view(self, request):
        if request.method == 'POST':
            form = OrderImportForm(request.POST, request.FILES)
            if form.is_valid():
                csv_file = form.cleaned_data['csv_file']
                decoded_file = csv_file.read().decode('utf-8').splitlines()
                reader = csv.DictReader(decoded_file)
                created_count = 0
                for row in reader:
                    try:
                        user_id = int(row.get('user_id', '').strip())
                        user = User.objects.get(pk=user_id)
                    except (User.DoesNotExist, ValueError, TypeError):
                        continue

                    order = Order.objects.create(
                        delivery_address=row.get('delivery_address', ''),
                        promo_code=row.get('promo_code', ''),
                        user=user,
                    )

                    product_ids_str = row.get('product_ids', '')
                    if product_ids_str:
                        product_ids = [
                            int(pid.strip())
                            for pid in product_ids_str.split(',')
                            if pid.strip()
                        ]
                        for pid in product_ids:
                            try:
                                product = Product.objects.get(pk=pid)
                                order.products.add(product)
                            except (Product.DoesNotExist, ValueError):
                                continue
                    created_count += 1

                messages.success(
                    request, f'Импортировано {created_count} заказов'
                )
                return redirect('admin:shopapp_order_changelist')
        else:
            form = OrderImportForm()
        return render(request, 'shopapp/admin/csv_form.html', {'form': form})