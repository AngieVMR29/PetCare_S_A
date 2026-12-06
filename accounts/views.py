from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from .forms import EmailAuthenticationForm, RegisterForm


def after_login(request):
    """Mejora de la iteración: cada rol llega a su pantalla principal después de ingresar."""
    user = request.user
    if not user.is_authenticated:
        return redirect('accounts:login')
    if user.is_provider:
        return redirect('catalog:dashboard')
    if user.is_owner:
        return redirect('catalog:search')
    return redirect('home')


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, '¡Cuenta creada! Bienvenido a PetCare.')
        return redirect('accounts:after_login')
    return render(request, 'accounts/register.html', {'form': form})


class PetCareLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = EmailAuthenticationForm
    redirect_authenticated_user = True
