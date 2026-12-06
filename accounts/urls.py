from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('registro/', views.register, name='register'),
    path('ingresar/', views.PetCareLoginView.as_view(), name='login'),
    path('inicio/', views.after_login, name='after_login'),
    path('salir/', LogoutView.as_view(), name='logout'),
]
