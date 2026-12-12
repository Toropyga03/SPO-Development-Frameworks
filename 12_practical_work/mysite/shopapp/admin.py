from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest

from .models import Product, Order, ProductImage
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

    def get_queryset(self, request):
        return Order.objects.select_related('user').prefetch_related('products')

    def user_verbose(self, obj: Order) -> str:
        return obj.user.first_name or obj.user.username