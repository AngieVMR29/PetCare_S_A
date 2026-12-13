import re

from django import forms

from .models import ProviderProfile, Service


class ProviderProfileForm(forms.ModelForm):
    class Meta:
        model = ProviderProfile
        fields = ('business_name', 'description', 'zone', 'schedule', 'phone')
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ('service_type', 'title', 'description', 'reference_price', 'is_active')
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}

    def clean_reference_price(self):
        price = self.cleaned_data['reference_price']
        if price < 0:
            raise forms.ValidationError('El precio no puede ser negativo.')
        return price


class PesosField(forms.DecimalField):
    """Precio en pesos escrito como lo haría una persona: 40.000, $40.000 o 40000."""

    widget = forms.TextInput

    def to_python(self, value):
        if value not in self.empty_values:
            value = re.sub(r'[^0-9]', '', str(value)) or 'x'  # 'x' produce el mensaje de valor inválido
        return super().to_python(value)

    def widget_attrs(self, widget):
        return {'inputmode': 'numeric', 'placeholder': 'Ej: 40.000'}


class SearchForm(forms.Form):
    service_type = forms.ChoiceField(
        label='Tipo', required=False, choices=[('', 'Todos los servicios')] + Service.Type.choices
    )
    zone = forms.CharField(label='Zona', required=False,
                           widget=forms.TextInput(attrs={'list': 'zonas', 'placeholder': 'Ej: Chapinero', 'autocomplete': 'off'}))
    min_price = PesosField(label='Precio mín.', required=False, min_value=0)
    max_price = PesosField(label='Precio máx.', required=False, min_value=0)

    def clean(self):
        # Mejora de la iteración: un rango de precio invertido se informa en lugar de mostrar cero resultados.
        data = super().clean()
        lo, hi = data.get('min_price'), data.get('max_price')
        if lo is not None and hi is not None and lo > hi:
            raise forms.ValidationError('El precio mínimo no puede ser mayor que el máximo.')
        return data
