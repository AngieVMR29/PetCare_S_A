from django.conf import settings
from django.db import models

from catalog.models import Service


class BookingRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pendiente'
        CONFIRMED = 'confirmed', 'Confirmada'
        REJECTED = 'rejected', 'Rechazada'
        CANCELLED = 'cancelled', 'Cancelada'
        COMPLETED = 'completed', 'Finalizada'

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='bookings')
    pet_name = models.CharField('Nombre de la mascota', max_length=80)
    pet_species = models.CharField('Especie / raza', max_length=80)
    date = models.DateField('Fecha')
    time = models.TimeField('Hora')
    notes = models.TextField('Notas', blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    rejection_reason = models.CharField('Motivo del rechazo', max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.pet_name} – {self.service.title} ({self.get_status_display()})'

    @property
    def can_be_cancelled(self):
        """RF-12: se puede cancelar una solicitud pendiente o confirmada antes de su fecha."""
        from django.utils import timezone
        return self.status in (self.Status.PENDING, self.Status.CONFIRMED) and self.date >= timezone.localdate()

    @property
    def can_be_completed(self):
        """El proveedor marca como finalizada una reserva confirmada cuya fecha ya llegó."""
        from django.utils import timezone
        return self.status == self.Status.CONFIRMED and self.date <= timezone.localdate()

    @property
    def can_be_reviewed(self):
        """HU-11: solo se califica un servicio finalizado y una sola vez."""
        return self.status == self.Status.COMPLETED and not hasattr(self, 'review')


class Review(models.Model):
    """HU-11: calificación de 1 a 5 y reseña de un servicio finalizado."""

    booking = models.OneToOneField(BookingRequest, on_delete=models.CASCADE, related_name='review')
    rating = models.PositiveSmallIntegerField('Calificación', choices=[(i, str(i)) for i in range(1, 6)])
    comment = models.TextField('Reseña', max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.rating}/5 – {self.booking.service.title}'


class Notification(models.Model):
    """HU-10: avisos dentro de la plataforma (además del correo)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
