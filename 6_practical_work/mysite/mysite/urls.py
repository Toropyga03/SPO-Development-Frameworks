from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path('shopapp/', include('shopapp.urls')),
#    path('req/', include('requestdataapp.urls')),
]
