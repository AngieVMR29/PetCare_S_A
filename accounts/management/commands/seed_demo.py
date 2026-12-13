import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from bookings.models import BookingRequest, Review
from catalog.models import ProviderProfile, Service

User = get_user_model()

PASSWORD = 'Prueba123*'

SERVICES = [
    ('vet', 'Consulta veterinaria general', 'Revisión completa y vacunación básica.', 60000),
    ('grooming', 'Baño y peluquería', 'Baño, corte de pelo y limpieza de oídos.', 45000),
    ('walk', 'Paseo de 1 hora', 'Paseo en parque cercano con recogida a domicilio.', 20000),
    ('sitting', 'Cuidado temporal por día', 'Cuidado en casa del proveedor, incluye alimentación.', 55000),
]

EXTRA_PROVIDERS = [
    ('proveedor_demo2', 'Diana', 'Huellitas Spa', 'Suba', [
        ('grooming', 'Baño y corte para perros pequeños', 38000), ('walk', 'Paseo grupal de 45 minutos', 15000)]),
    ('proveedor_demo3', 'Andrés', 'VetCasa', 'Kennedy', [
        ('vet', 'Consulta veterinaria a domicilio', 70000), ('sitting', 'Guardería de día', 40000)]),
]


class Command(BaseCommand):
    help = 'Carga datos de prueba (usuarios, proveedor, servicios y una reserva). Es idempotente.'

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username='admin_demo',
            defaults={'email': 'admin@petcare.test', 'is_staff': True, 'is_superuser': True},
        )
        owner, _ = User.objects.get_or_create(
            username='propietario_demo',
            defaults={'email': 'propietario@petcare.test', 'first_name': 'Laura', 'last_name': 'Gómez',
                      'role': User.Role.OWNER},
        )
        provider_user, _ = User.objects.get_or_create(
            username='proveedor_demo',
            defaults={'email': 'proveedor@petcare.test', 'first_name': 'Carlos', 'last_name': 'Ruiz',
                      'role': User.Role.PROVIDER},
        )
        for user in (admin, owner, provider_user):
            user.set_password(PASSWORD)
            user.save()

        profile, _ = ProviderProfile.objects.get_or_create(
            user=provider_user,
            defaults={'business_name': 'Patitas Felices', 'zone': 'Chapinero',
                      'description': 'Centro de servicios para mascotas.',
                      'schedule': 'Lun a Sáb, 8:00 a 18:00', 'phone': '3001234567'},
        )

        services = []
        for service_type, title, description, price in SERVICES:
            service, _ = Service.objects.get_or_create(
                provider=profile, title=title,
                defaults={'service_type': service_type, 'description': description, 'reference_price': price},
            )
            services.append(service)

        # Otros proveedores para que la búsqueda y los filtros tengan con qué comparar.
        for username, first, business, zone, items in EXTRA_PROVIDERS:
            u, _ = User.objects.get_or_create(
                username=username,
                defaults={'email': f'{username}@petcare.test', 'first_name': first, 'role': User.Role.PROVIDER},
            )
            u.set_password(PASSWORD)
            u.save()
            p, _ = ProviderProfile.objects.get_or_create(
                user=u, defaults={'business_name': business, 'zone': zone, 'schedule': 'Lun a Vie, 7:00 a 19:00',
                                  'description': f'Servicios para mascotas en {zone}.'},
            )
            for service_type, title, price in items:
                Service.objects.get_or_create(provider=p, title=title,
                                              defaults={'service_type': service_type, 'reference_price': price})

        # Un servicio ya finalizado y calificado (HU-11), para ver reseñas en el perfil.
        done, _ = BookingRequest.objects.get_or_create(
            owner=owner, service=services[0], pet_name='Max', status=BookingRequest.Status.COMPLETED,
            defaults={'pet_species': 'Perro - Golden Retriever',
                      'date': datetime.date.today() - datetime.timedelta(days=7),
                      'time': datetime.time(9, 0)},
        )
        Review.objects.get_or_create(booking=done, defaults={
            'rating': 5, 'comment': 'Muy amables y puntuales. Me explicaron todo el plan de vacunas.'})

        # Un paseo confirmado para hoy, para que el proveedor pueda marcarlo como finalizado (tarea T6).
        paseo_hoy = Service.objects.filter(provider=profile, service_type='walk').first()
        if paseo_hoy:
            BookingRequest.objects.get_or_create(
                owner=owner, service=paseo_hoy, pet_name='Rocky',
                defaults={'pet_species': 'Perro - Beagle', 'status': BookingRequest.Status.CONFIRMED,
                          'date': datetime.date.today(), 'time': datetime.time(7, 0)},
            )

        # Un paseo ya finalizado sin calificar, para la tarea T5 de las pruebas de usabilidad.
        paseo = Service.objects.filter(title='Paseo grupal de 45 minutos').first()
        if paseo:
            BookingRequest.objects.get_or_create(
                owner=owner, service=paseo, pet_name='Luna',
                defaults={'pet_species': 'Perro - Criollo', 'status': BookingRequest.Status.COMPLETED,
                          'date': datetime.date.today() - datetime.timedelta(days=2),
                          'time': datetime.time(16, 0)},
            )

        BookingRequest.objects.get_or_create(
            owner=owner, service=services[1], pet_name='Max',
            defaults={'pet_species': 'Perro - Golden Retriever',
                      'date': datetime.date.today() + datetime.timedelta(days=3),
                      'time': datetime.time(10, 0), 'notes': 'Es muy juguetón, pelo largo.'},
        )

        self.stdout.write(self.style.SUCCESS(f'Datos de prueba listos. Contraseña de todos: {PASSWORD}'))
        self.stdout.write('  admin_demo / propietario_demo / proveedor_demo')
