import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# INSTALLED_APPS (Incluye todas las Apps y librerías)
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Mis Apps
    'usuarios',
    'alumnos', 
    'scraper',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'], # Directorio de plantillas global
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# URLs de autenticación
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# Configuración de Archivos
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles' # Necesario para Render (Consigna 4)

# Configuración de Correo Electrónico (CRUCIAL)
# Para desarrollo (muestra emails en consola):
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend' 

# Para producción (Render), usarías variables de entorno:
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = os.environ.get('EMAIL_PORT', 587)
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_USER', 'silvaagustin.s.a8@gmail.com')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_PASSWORD', 'lgil txtr vpvl ztox')
DEFAULT_FROM_EMAIL = 'no-reply@mi-parcial.com' # Usa esto para el remitente

# ... (Otros ajustes por defecto) ...
SECRET_KEY = 'django-insecure-tu_clave_secreta_aqui'
DEBUG = True
ALLOWED_HOSTS = []