from django.shortcuts import render, redirect
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from .forms import CustomUserCreationForm # Importamos el formulario custom

def home(request):
    return render(request, 'usuarios/home.html')

def registro(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST) # Usamos el formulario custom
        if form.is_valid():
            user = form.save()
            
            # --- Enviar correo de bienvenida (Consigna 1) ---
            asunto = '¡Bienvenido a la Plataforma Educativa!'
            mensaje = f'Hola {user.username},\n\nGracias por registrarte. Ahora puedes comenzar a gestionar a tus alumnos.\n\nAtentamente,\nEl Equipo.'
            
            try:
                # Usamos el email que el usuario proporcionó
                send_mail(asunto, mensaje, settings.DEFAULT_FROM_EMAIL, [user.email])
            except Exception as e:
                # En desarrollo, esto imprime el error en la consola
                print(f"Error al enviar correo de bienvenida: {e}") 
            # -----------------------------------------------------------

            login(request, user)
            return redirect('dashboard') 
    else:
        form = CustomUserCreationForm()
    return render(request, 'usuarios/registro.html', {'form': form})

def iniciar_sesion(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'usuarios/login.html', {'form': form})

def cerrar_sesion(request):
    logout(request)
    return redirect('home')

@login_required(login_url='/login/')
def dashboard(request):
    # Consigna 2: Página principal (Dashboard), solo accesible si está autenticado
    return render(request, 'usuarios/dashboard.html')