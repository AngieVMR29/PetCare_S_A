from django import forms
from django.utils import timezone

from .models import BookingRequest, Review


class BookingForm(forms.ModelForm):
    class Meta:
        model = BookingRequest
        fields = ('pet_name', 'pet_species', 'date', 'time', 'notes')
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Mejora de usabilidad: el calendario del navegador no deja elegir días pasados.
        self.fields['date'].widget.attrs['min'] = timezone.localdate().isoformat()
        self.fields['pet_species'].widget.attrs['placeholder'] = 'Ej: Perro - Criollo'

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate():
            raise forms.ValidationError('La fecha no puede ser pasada.')
        return date

    def clean(self):
        # Mejora de la iteración: una reserva para hoy no puede tener una hora que ya pasó.
        data = super().clean()
        date, time = data.get('date'), data.get('time')
        if date and time and date == timezone.localdate():
            now = timezone.localtime().time()
            if time <= now:
                self.add_error('time', 'La hora ya pasó. Elige una hora posterior a la actual.')
        return data


class RejectForm(forms.Form):
    reason = forms.CharField(label='Motivo (opcional)', required=False, max_length=255)


class ReviewForm(forms.ModelForm):
    # Sin opción vacía ("Select an option"): solo de 5 a 1 estrellas, con texto que explica cada valor.
    rating = forms.TypedChoiceField(
        label='Calificación', coerce=int,
        choices=[(5, '★★★★★ Excelente'), (4, '★★★★ Bueno'), (3, '★★★ Regular'), (2, '★★ Malo'), (1, '★ Muy malo')],
        widget=forms.RadioSelect(attrs={'class': 'choices col'}),
        error_messages={'required': 'Elige de 1 a 5 estrellas.'},
    )

    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3, 'placeholder': '¿Cómo te fue con el servicio?'}),
        }
