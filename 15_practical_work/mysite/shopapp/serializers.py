from rest_framework import serializers
from .models import Product, Order


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = (
            'pk',
            'name',
            'price',
            'description',
            'discount',
            'archived',
            'created_at',
            'preview',
        )


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = (
            'pk',
            'delivery_address',
            'promo_code',
            'created_at',
            'user',
            'products',
            'receipt',
        )