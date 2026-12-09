from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.http import HttpRequest, HttpResponse
from django.contrib.auth.views import LogoutView
from django.views.generic import TemplateView, CreateView
from django.urls import reverse_lazy
from django.contrib.auth.forms import UserCreationForm
from .models import Profile

class AboutMeView(TemplateView):
    template_name = "myauth/about_me.html"

class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy('myauth:about_me')

    def form_valid(self, form):
         response = super().form_valid(form)
         Profile.objects.create(user=self.object)
         username=form.cleaned_data.get('username')
         password=form.cleaned_data.get('password1')
         user=authenticate(
            self.request,
            username=username,
            password=password,)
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
    response = HttpResponse( 'Cookie_set' )
    response.set_cookie('foo','bar', max_age=3600)
    return response


def get_cookie_vew (request: HttpRequest ) -> HttpResponse:
    value = request.COOKIES.get (' foo ', 'default_value')
    return HttpResponse(f'Cookie value: {value}')