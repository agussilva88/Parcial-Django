from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User # Para relacionar con el usuario logueado

class Alumno(models.Model):
    # Relación con el usuario que lo creó (Consigna 2)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE) 
    
    # Mínimo de 3 campos (Consigna 2)
    nombre = models.CharField(max_length=150) 
    edad = models.IntegerField() 
    nota_final = models.DecimalField(max_digits=4, decimal_places=2) 
    
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} ({self.usuario.username})"
    
    def get_absolute_url(self):
        return reverse('alumno_list')