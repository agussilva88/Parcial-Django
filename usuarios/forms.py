from django.contrib.auth.forms import UserCreationForm
from django import forms

# Usamos un formulario personalizado para asegurar el campo 'email'
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="Necesario para el correo de bienvenida.") 

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('email',)