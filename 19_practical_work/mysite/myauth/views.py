from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth.views import LogoutView
from django.contrib.admin.views.decorators import staff_member_required
from django.views.generic import TemplateView, CreateView, ListView, DetailView, UpdateView
from django.views.generic.detail import SingleObjectMixin
from django.urls import reverse_lazy
from django.contrib.messages.views import SuccessMessageMixin
from django.db import models
from django.core.exceptions import PermissionDenied

from .models import Profile


class AboutMeView(TemplateView):
    template_name = "myauth/about_me.html"

    def get_profile(self):
        if not self.request.user.is_authenticated:
            return None
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = self.get_profile()
        return context

    def post(self, request, *args, **kwargs):
        profile = self.get_profile()
        if profile and 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
            profile.save()
        return redirect('myauth:about_me')


class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy('myauth:about_me')

    def form_valid(self, form):
        response = super().form_valid(form)
        Profile.objects.create(user=self.object)
        username = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password1')
        user = authenticate(
            self.request,
            username=username,
            password=password,
        )
        login(request=self.request, user=user)
        return response


def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'GET':
        if request.user.is_authenticated:
            return redirect('/admin')
        return render(request, 'myauth/login.html')

    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('/admin')
        else:
            return render(request, 'myauth/login.html', {'error': 'Неверный логин или пароль'})

    return render(request, 'myauth/login.html')


class MyLogoutView(LogoutView):
    next_page = reverse_lazy('myauth:login')


def set_cookie_view(request: HttpRequest) -> HttpResponse:
    response = HttpResponse('Cookie_set')
    response.set_cookie('foo', 'bar', max_age=3600)
    return response


def get_cookie_vew(request: HttpRequest) -> HttpResponse:
    value = request.COOKIES.get('foo', 'default_value')
    return HttpResponse(f'Cookie value: {value}')


# ==================== Users List View ====================

class UsersListView(ListView):
    queryset = User.objects.all()
    template_name = 'myauth/users_list.html'
    context_object_name = 'users'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        users_with_profiles = []
        for user in context['users']:
            try:
                profile = user.profile
            except Profile.DoesNotExist:
                profile = None
            users_with_profiles.append({
                'user': user,
                'profile': profile,
            })
        context['users_with_profiles'] = users_with_profiles
        return context


# ==================== User Detail View ====================

class UserDetailView(DetailView):
    model = User
    template_name = 'myauth/user_detail.html'
    context_object_name = 'user'

    def get_object(self, queryset=None):
        return get_object_or_404(User, pk=self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        try:
            context['profile'] = user.profile
        except Profile.DoesNotExist:
            context['profile'] = None
        context['can_edit'] = (
            self.request.user.is_staff or
            self.request.user == user
        )
        return context


# ==================== Profile Update View ====================

class ProfileUpdateView(UpdateView):
    model = Profile
    fields = ['bio', 'avatar', 'agreement_accepted']
    template_name = 'myauth/profile_update.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        user_id = self.kwargs['pk']
        user = get_object_or_404(User, pk=user_id)
        # Проверка прав: is_staff или владелец профиля
        if not (self.request.user.is_staff or self.request.user == user):
            raise PermissionDenied("У вас нет прав для обновления этого профиля")
        profile, _ = Profile.objects.get_or_create(user=user)
        return profile

    def get_success_url(self):
        return reverse_lazy('myauth:user_detail', kwargs={'pk': self.kwargs['pk']})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.object.user
        return context
