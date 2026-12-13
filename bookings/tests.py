import datetime

from django.test import Client, TestCase

from accounts.models import User
from bookings.models import BookingRequest, Notification, Review
from catalog.models import Service

PWD = 'Clave12345x'


class MvpFlowTests(TestCase):
    """Flujo completo del MVP: registro, publicar, buscar, reservar, aceptar, cancelar."""

    def test_full_flow(self):
        prov, owner = Client(), Client()

        # HU-01 registro de ambos roles
        r = prov.post('/cuenta/registro/', {'first_name': 'Vet', 'email': 'p@x.co', 'role': 'provider', 'password1': PWD, 'password2': PWD, 'consent': 'on'})
        self.assertEqual(r.status_code, 302)
        r = owner.post('/cuenta/registro/', {'first_name': 'Ana', 'email': 'o@x.co', 'role': 'owner', 'password1': PWD, 'password2': PWD, 'consent': 'on'})
        self.assertEqual(r.status_code, 302)

        # HU-03 perfil y servicio
        self.assertEqual(prov.post('/panel/perfil/', {'business_name': 'Vet Feliz', 'zone': 'Chapinero'}).status_code, 302)
        self.assertEqual(prov.post('/panel/servicios/nuevo/', {'service_type': 'vet', 'title': 'Consulta', 'reference_price': '50000', 'is_active': 'on'}).status_code, 302)
        service = Service.objects.get()

        # HU-04/05/06 búsqueda, filtros y perfil
        self.assertContains(owner.get('/buscar/?service_type=vet&zone=chapi'), 'Consulta')
        self.assertNotContains(owner.get('/buscar/?service_type=walk'), 'Consulta')
        self.assertContains(owner.get(f'/proveedores/{service.provider.pk}/'), 'Solicitar servicio')

        # HU-07 solicitud (fecha pasada rechazada)
        past = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        owner.post(f'/reservar/{service.pk}/', {'pet_name': 'Rex', 'pet_species': 'Perro', 'date': past, 'time': '10:00'})
        self.assertEqual(BookingRequest.objects.count(), 0)
        future = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
        r = owner.post(f'/reservar/{service.pk}/', {'pet_name': 'Rex', 'pet_species': 'Perro', 'date': future, 'time': '10:00'})
        self.assertEqual(r.status_code, 302)
        booking = BookingRequest.objects.get()
        self.assertEqual(booking.status, 'pending')

        # HU-08 / HU-10 el proveedor acepta y el propietario recibe aviso
        self.assertEqual(prov.get('/panel/').status_code, 200)
        self.assertContains(prov.get('/solicitudes/'), 'Rex')
        prov.post(f'/solicitudes/{booking.pk}/aceptar/')
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'confirmed')
        self.assertTrue(Notification.objects.filter(user__email='o@x.co').exists())

        # HU-09 cancelar
        self.assertEqual(owner.get('/mis-reservas/').status_code, 200)
        owner.post(f'/mis-reservas/{booking.pk}/cancelar/')
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'cancelled')

        # RNF-06 control por rol
        self.assertEqual(owner.get('/solicitudes/').status_code, 403)
        self.assertTrue(User.objects.filter(email='p@x.co', role='provider').exists())


class IterationTests(TestCase):
    """Pruebas de la iteración del Sprint 4: HU-11 y mejoras de validación."""

    def setUp(self):
        self.owner = User.objects.create_user('o@x.co', 'o@x.co', PWD, first_name='Ana', role='owner')
        self.prov = User.objects.create_user('p@x.co', 'p@x.co', PWD, first_name='Vet', role='provider')
        from catalog.models import ProviderProfile
        profile = ProviderProfile.objects.create(user=self.prov, business_name='Vet Feliz', zone='Chapinero')
        self.service = Service.objects.create(provider=profile, service_type='vet', title='Consulta', reference_price=50000)
        self.oc, self.pc = Client(), Client()
        self.oc.force_login(self.owner)
        self.pc.force_login(self.prov)

    def _booking(self, days, status='confirmed'):
        return BookingRequest.objects.create(owner=self.owner, service=self.service, pet_name='Rex', pet_species='Perro',
                                             date=datetime.date.today() + datetime.timedelta(days=days),
                                             time=datetime.time(10, 0), status=status)

    def test_review_flow(self):
        b = self._booking(0)
        # El propietario no puede calificar una reserva que no está finalizada.
        self.oc.post(f'/mis-reservas/{b.pk}/calificar/', {'rating': 5})
        self.assertFalse(Review.objects.exists())
        # El proveedor la finaliza y el propietario recibe un aviso.
        self.pc.post(f'/solicitudes/{b.pk}/finalizar/')
        b.refresh_from_db()
        self.assertEqual(b.status, 'completed')
        self.assertTrue(Notification.objects.filter(user=self.owner, message__contains='finalizado').exists())
        # HU-11: califica de 1 a 5 y la reseña aparece en el perfil del proveedor.
        self.oc.post(f'/mis-reservas/{b.pk}/calificar/', {'rating': 4, 'comment': 'Muy buena atención'})
        self.assertEqual(Review.objects.get().rating, 4)
        page = self.oc.get(f'/proveedores/{self.service.provider.pk}/')
        self.assertContains(page, 'Muy buena atención')
        self.assertContains(page, '4,0')
        self.assertContains(self.oc.get('/buscar/'), '4,0')
        # No puede calificar dos veces el mismo servicio.
        self.oc.post(f'/mis-reservas/{b.pk}/calificar/', {'rating': 1})
        self.assertEqual(Review.objects.count(), 1)

    def test_future_booking_cannot_be_completed(self):
        b = self._booking(3)
        self.pc.post(f'/solicitudes/{b.pk}/finalizar/')
        b.refresh_from_db()
        self.assertEqual(b.status, 'confirmed')

    def test_invalid_price_range_is_reported(self):
        self.assertContains(self.oc.get('/buscar/?min_price=90000&max_price=10000'), 'no puede ser mayor')

    def test_login_redirects_by_role(self):
        c = Client()
        r = c.post('/cuenta/ingresar/', {'username': 'p@x.co', 'password': PWD}, follow=True)
        self.assertEqual(r.redirect_chain[-1][0], '/panel/')
        c = Client()
        r = c.post('/cuenta/ingresar/', {'username': 'o@x.co', 'password': PWD}, follow=True)
        self.assertEqual(r.redirect_chain[-1][0], '/buscar/')


class UsabilityImprovementsTests(TestCase):
    """Mejoras de interfaz de la iteración (RNF-07, H-05 y H-06 de la Actividad 2)."""

    def test_register_requires_explicit_consent(self):
        c = Client()
        r = c.post('/cuenta/registro/', {'first_name': 'Ana', 'email': 'a@x.co', 'role': 'owner',
                                          'password1': PWD, 'password2': PWD})
        self.assertContains(r, 'Debes autorizar el tratamiento de datos')
        self.assertFalse(User.objects.filter(email='a@x.co').exists())

    def test_prices_use_colombian_format(self):
        from catalog.models import ProviderProfile
        prov = User.objects.create_user('p@x.co', 'p@x.co', PWD, role='provider')
        profile = ProviderProfile.objects.create(user=prov, business_name='Vet', zone='Suba')
        Service.objects.create(provider=profile, service_type='grooming', title='Baño', reference_price=45000)
        r = Client().get('/buscar/')
        self.assertContains(r, '$45.000 COP')
        self.assertContains(r, '1 servicio encontrado')

    def test_home_shows_four_categories(self):
        r = Client().get('/')
        for label in ('Veterinaria', 'Peluquería', 'Paseo', 'Cuidado temporal'):
            self.assertContains(r, label)


class HeuristicReviewTests(TestCase):
    """Correcciones de la evaluación heurística del MVP."""

    def setUp(self):
        from accounts.models import User
        from catalog.models import ProviderProfile, Service
        self.owner = User.objects.create_user('o@x.co', 'o@x.co', 'Clave12345', role=User.Role.OWNER, first_name='Laura')
        prov = User.objects.create_user('p@x.co', 'p@x.co', 'Clave12345', role=User.Role.PROVIDER, first_name='Carlos')
        profile = ProviderProfile.objects.create(user=prov, business_name='Patitas', zone='Chapinero')
        self.service = Service.objects.create(provider=profile, service_type='grooming', title='Baño', reference_price=45000)
        self.client.login(username='o@x.co', password='Clave12345')

    def test_past_booking_cannot_be_cancelled_and_user_is_told(self):
        import datetime
        b = BookingRequest.objects.create(owner=self.owner, service=self.service, pet_name='Max', pet_species='Perro',
                                          date=datetime.date.today() - datetime.timedelta(days=2),
                                          time=datetime.time(9), status='confirmed')
        page = self.client.get('/mis-reservas/').content.decode()
        self.assertNotIn('>Cancelar<', page)
        r = self.client.post(f'/mis-reservas/{b.pk}/cancelar/', follow=True)
        self.assertContains(r, 'ya no se puede cancelar')
        b.refresh_from_db()
        self.assertEqual(b.status, 'confirmed')

    def test_notices_use_colombian_date(self):
        import datetime
        d = datetime.date.today() + datetime.timedelta(days=5)
        self.client.post(f'/reservar/{self.service.pk}/', {'pet_name': 'Max', 'pet_species': 'Perro', 'date': d, 'time': '10:00'})
        self.assertTrue(Notification.objects.filter(message__contains=d.strftime('%d/%m/%Y')).exists())


class HeuristicUiTests(TestCase):
    def setUp(self):
        from catalog.models import ProviderProfile
        prov = User.objects.create_user('p2@x.co', 'p2@x.co', 'Clave12345', role=User.Role.PROVIDER)
        p = ProviderProfile.objects.create(user=prov, business_name='Huellitas', zone='Suba')
        self.s = Service.objects.create(provider=p, service_type='walk', title='Paseo', reference_price=15000)

    def test_zone_suggestions_and_back_link_keep_filters(self):
        page = self.client.get('/buscar/?service_type=walk').content.decode()
        self.assertIn('<option value="Suba">', page)
        self.assertIn(f'?service_type=walk#servicio-{self.s.pk}', page)
        detail = self.client.get(f'/proveedores/{self.s.provider.pk}/?service_type=walk').content.decode()
        self.assertIn('/buscar/?service_type=walk', detail)


class SimulatedTestFixes(TestCase):
    """Correcciones de la prueba con usuarios simulados."""

    def test_login_with_email_for_demo_style_accounts(self):
        User.objects.create_user('cuenta_demo', 'demo@x.co', 'Clave12345', role=User.Role.OWNER)
        r = self.client.post('/cuenta/ingresar/', {'username': 'Demo@x.co', 'password': 'Clave12345'})
        self.assertEqual(r.status_code, 302)


class SimulatedTestUiFixes(TestCase):
    def test_price_filter_accepts_colombian_format(self):
        from catalog.models import ProviderProfile
        prov = User.objects.create_user('p3@x.co', 'p3@x.co', 'Clave12345', role=User.Role.PROVIDER)
        p = ProviderProfile.objects.create(user=prov, business_name='Vet', zone='Kennedy', schedule='Lun a Vie, 8 a 17')
        Service.objects.create(provider=p, service_type='vet', title='Consulta', reference_price=45000)
        Service.objects.create(provider=p, service_type='vet', title='Cirugía', reference_price=300000)
        page = self.client.get('/buscar/', {'max_price': '$50.000'}).content.decode()
        self.assertIn('1 servicio encontrado', page)
        self.assertIn('Consulta', page)
