from django.urls import path
from django.contrib.auth.views import LoginView

from .views import (
    get_cookie_vew,
    set_cookie_view,
    MyLogoutView,
    AboutMeView,
    RegisterView,
)

app_name = 'myauth'

urlpatterns = [
    path('about-me/', AboutMeView.as_view(), name='about_me'),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(
        template_name='myauth/login.html',
        redirect_authenticated_user=True,                             
                                     ), name='login'),
    path('logout/', MyLogoutView.as_view(), name='logout'),
#    path('register/', views.register_view, name='register'),
    path('cookie/set/',set_cookie_view, name='cookie-set'),
    path("cookie/get/", get_cookie_vew, name='cookie-get'),
]
