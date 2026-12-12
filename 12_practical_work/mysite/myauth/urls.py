from django.urls import path
from django.contrib.auth.views import LoginView

from .views import (
    get_cookie_vew,
    set_cookie_view,
    MyLogoutView,
    AboutMeView,
    RegisterView,
    UsersListView,
    UserDetailView,
    ProfileUpdateView,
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
    path('users/', UsersListView.as_view(), name='users_list'),
    path('users/<int:pk>/', UserDetailView.as_view(), name='user_detail'),
    path('users/<int:pk>/update/', ProfileUpdateView.as_view(), name='user_update'),
    path('cookie/set/', set_cookie_view, name='cookie-set'),
    path("cookie/get/", get_cookie_vew, name='cookie-get'),
]
