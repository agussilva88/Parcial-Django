from django.urls import path
from .views import AlumnoListView, AlumnoCreateView, AlumnoUpdateView, AlumnoDeleteView, generar_y_enviar_pdf

urlpatterns = [
    path('', AlumnoListView.as_view(), name='alumno_list'),
    path('crear/', AlumnoCreateView.as_view(), name='alumno_create'),
    path('<int:pk>/editar/', AlumnoUpdateView.as_view(), name='alumno_update'),
    path('<int:pk>/borrar/', AlumnoDeleteView.as_view(), name='alumno_delete'),
    # Consigna 3: Generación y envío de PDF
    path('<int:pk>/enviar-pdf/', generar_y_enviar_pdf, name='enviar_pdf'),
]