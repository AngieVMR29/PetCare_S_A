from django.urls import path

from . import views

app_name = 'bookings'

urlpatterns = [
    path('reservar/<int:service_id>/', views.create_booking, name='create'),
    path('mis-reservas/', views.my_bookings, name='my_bookings'),
    path('mis-reservas/<int:pk>/cancelar/', views.cancel_booking, name='cancel'),
    path('solicitudes/', views.received_requests, name='received'),
    path('solicitudes/<int:pk>/aceptar/', views.accept_booking, name='accept'),
    path('solicitudes/<int:pk>/rechazar/', views.reject_booking, name='reject'),
    path('mis-reservas/<int:pk>/calificar/', views.review_booking, name='review'),
    path('solicitudes/<int:pk>/finalizar/', views.complete_booking, name='complete'),
    path('notificaciones/', views.notifications, name='notifications'),
]
