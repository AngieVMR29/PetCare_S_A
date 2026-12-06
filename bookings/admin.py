from django.contrib import admin

from .models import BookingRequest, Notification, Review


@admin.register(BookingRequest)
class BookingRequestAdmin(admin.ModelAdmin):
    list_display = ('pet_name', 'service', 'owner', 'date', 'status')
    list_filter = ('status',)


admin.site.register(Notification)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """RF-16: el administrador puede revisar y eliminar reseñas inapropiadas."""
    list_display = ('booking', 'rating', 'created_at')
    list_filter = ('rating',)
