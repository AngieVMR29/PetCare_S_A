from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class RegisterForm(UserCreationForm):
    """HU-01: registro con nombre, correo, contraseña (mín. 8) y rol."""

    ROLE_CHOICES = [(User.Role.OWNER, 'Propietario de mascota'), (User.Role.PROVIDER, 'Proveedor de servicios')]

    first_name = forms.CharField(label='Nombre', max_length=150)
    email = forms.EmailField(label='Correo electrónico')
    role = forms.ChoiceField(label='Soy', choices=ROLE_CHOICES, initial=User.Role.OWNER,
                             widget=forms.RadioSelect(attrs={'class': 'choices'}))
    # RNF-07: consentimiento explícito (antes era solo un texto informativo).
    consent = forms.BooleanField(
        label='Autorizo el tratamiento de mis datos personales conforme a la Ley 1581 de 2012.',
        error_messages={'required': 'Debes autorizar el tratamiento de datos para crear la cuenta.'},
    )

    class Meta:
        model = User
        fields = ('first_name', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Mejora de usabilidad: una sola ayuda corta en lugar de la lista larga de reglas.
        self.fields['password1'].help_text = 'Mínimo 8 caracteres, que no sean solo números.'
        self.fields['password2'].label = 'Repite la contraseña'
        self.fields['password2'].help_text = ''
        self.fields['email'].widget.attrs.update({'autocomplete': 'email', 'inputmode': 'email'})

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Ya existe una cuenta con este correo.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email  # el correo es el identificador de acceso
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
        return user


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.CharField(label='Correo electrónico')
    error_messages = {
        **AuthenticationForm.error_messages,
        'invalid_login': 'Correo o contraseña incorrectos.',  # no revela cuál falló (HU-02)
    }

    def clean_username(self):
        # Se puede ingresar con el correo aunque el usuario tenga otro nombre de usuario
        # (hallazgo de la prueba simulada: las cuentas de prueba pedían escribir un usuario en un campo de correo).
        value = self.cleaned_data['username'].strip().lower()
        user = User.objects.filter(email__iexact=value).first()
        return user.username if user else value
