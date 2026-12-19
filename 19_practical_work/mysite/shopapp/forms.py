from django import forms
from .models import Product, Order

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'description', 'discount']


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['delivery_address', 'promo_code', 'user', 'products']
        widgets = {
            'products': forms.SelectMultiple(),
        }


class OrderImportForm(forms.Form):
    csv_file = forms.FileField(label='Выберите CSV файл')
    