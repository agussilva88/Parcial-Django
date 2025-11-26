import io
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.core.mail import EmailMessage
from django.conf import settings
from django.contrib import messages # Importar para mensajes de éxito/error
from django.contrib.auth.decorators import login_required

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

from .models import Alumno

# Vistas CRUD filtradas por usuario
class AlumnoListView(LoginRequiredMixin, ListView):
    model = Alumno
    template_name = 'alumnos/alumno_list.html'
    context_object_name = 'alumnos'

    # Solo muestra alumnos creados por el usuario logueado
    def get_queryset(self):
        return Alumno.objects.filter(usuario=self.request.user).order_by('nombre')

class AlumnoCreateView(LoginRequiredMixin, CreateView):
    model = Alumno
    fields = ['nombre', 'edad', 'nota_final']
    template_name = 'alumnos/alumno_form.html'
    success_url = reverse_lazy('alumno_list')
    
    # Asigna automáticamente el usuario logueado
    def form_valid(self, form):
        form.instance.usuario = self.request.user
        return super().form_valid(form)

class AlumnoUpdateView(LoginRequiredMixin, UpdateView):
    model = Alumno
    fields = ['nombre', 'edad', 'nota_final']
    template_name = 'alumnos/alumno_form.html'
    success_url = reverse_lazy('alumno_list')
    
    # Seguridad: solo puede editar sus propios alumnos
    def get_queryset(self):
        return Alumno.objects.filter(usuario=self.request.user)

class AlumnoDeleteView(LoginRequiredMixin, DeleteView):
    model = Alumno
    template_name = 'alumnos/alumno_confirm_delete.html'
    success_url = reverse_lazy('alumno_list')
    
    # Seguridad: solo puede borrar sus propios alumnos
    def get_queryset(self):
        return Alumno.objects.filter(usuario=self.request.user)


# Vista para generar y enviar PDF (Consigna 3)
@login_required(login_url='/login/')
def generar_y_enviar_pdf(request, pk):
    # Aseguramos que el usuario solo pueda enviar reportes de sus propios alumnos
    alumno = get_object_or_404(Alumno, pk=pk, usuario=request.user)
    
    # 1. GENERACIÓN DEL PDF en memoria (ReportLab)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(f"<font size=18 color='#337ab7'>REPORTE INDIVIDUAL: {alumno.nombre}</font>", styles['h1']))
    story.append(Spacer(1, 18))

    # Tabla de Datos
    data = [
        ['Campo', 'Valor'],
        ['Nombre:', alumno.nombre],
        ['Edad:', str(alumno.edad)],
        ['Nota Final:', str(alumno.nota_final)],
        ['Generado Por:', request.user.username],
    ]
    
    table = Table(data, colWidths=[150, 350])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#007bff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
    ]))
    story.append(table)
    
    doc.build(story)
    
    pdf_content = buffer.getvalue()
    buffer.close()

    # 2. ENVÍO DEL CORREO ELECTRÓNICO
    asunto = f"[Reporte Alumno] Datos de {alumno.nombre}"
    cuerpo = f"Estimado/a docente (o usuario),\n\nAdjunto encontrarás el reporte del alumno {alumno.nombre} (Nota: {alumno.nota_final}).\n\nSaludos,\n{request.user.username}"
    
    # Destinatario: el email del usuario logueado (actuando como 'docente' o 'receptor')
    destinatario = request.user.email if request.user.email else settings.DEFAULT_FROM_EMAIL 
    
    email = EmailMessage(
        subject=asunto,
        body=cuerpo,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[destinatario]
    )
    
    # Adjuntar el PDF
    email.attach(f'reporte_{alumno.nombre.replace(" ", "_")}.pdf', pdf_content, 'application/pdf')
    
    try:
        email.send(fail_silently=False)
        messages.success(request, f"✅ PDF de {alumno.nombre} enviado correctamente a {destinatario}.")
    except Exception as e:
        messages.error(request, f"❌ Error al enviar el PDF por correo. Revisa la configuración SMTP en settings.py: {e}")
        
    return redirect('alumno_list')