from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone

class Empresa(models.Model):
    nombre = models.CharField(max_length=200)
    rut = models.CharField(max_length=12, unique=True)
    direccion = models.CharField(max_length=300)
    telefono = models.CharField(max_length=15)
    email = models.EmailField()
    nombre_contacto = models.CharField(max_length=200)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Empresa"
        verbose_name_plural = "Empresas"

    def __str__(self):
        return self.nombre


class Estudiante(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    rut = models.CharField(max_length=12, unique=True)
    carrera = models.CharField(max_length=200)
    telefono = models.CharField(max_length=15)
    
    class Meta:
        verbose_name = "Estudiante"
        verbose_name_plural = "Estudiantes"

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.rut}"


class Practica(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('en_curso', 'En Curso'),
        ('finalizada', 'Finalizada'),
        ('cancelada', 'Cancelada'),
    ]
    
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name='practicas')
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='practicas')
    fecha_inicio = models.DateField()
    fecha_termino = models.DateField()
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    descripcion = models.TextField()
    supervisor_empresa = models.CharField(max_length=200)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Práctica"
        verbose_name_plural = "Prácticas"

    def clean(self):
        if self.fecha_inicio >= self.fecha_termino:
            raise ValidationError('La fecha de inicio debe ser anterior a la fecha de término')

    def __str__(self):
        return f"Práctica {self.estudiante.user.get_full_name()} - {self.empresa.nombre}"


class Actividad(models.Model):
    practica = models.ForeignKey(Practica, on_delete=models.CASCADE, related_name='actividades')
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    fecha_realizacion = models.DateField()
    horas_trabajadas = models.DecimalField(max_digits=5, decimal_places=2)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Actividad"
        verbose_name_plural = "Actividades"
        ordering = ['-fecha_realizacion']

    def clean(self):
        if self.practica:
            if self.fecha_realizacion < self.practica.fecha_inicio:
                raise ValidationError('La actividad no puede ser anterior al inicio de la práctica')
            if self.fecha_realizacion > self.practica.fecha_termino:
                raise ValidationError('La actividad no puede ser posterior al término de la práctica')

    def __str__(self):
        return f"{self.titulo} - {self.fecha_realizacion}"


class Evidencia(models.Model):
    ESTADOS_CUMPLIMIENTO = [
        ('completo', 'Completo'),
        ('parcial', 'Parcial'),
        ('pendiente', 'Pendiente'),
    ]
    
    actividad = models.ForeignKey(Actividad, on_delete=models.CASCADE, related_name='evidencias')
    archivo = models.FileField(upload_to='evidencias/%Y/%m/')
    descripcion = models.CharField(max_length=300)
    estado_cumplimiento = models.CharField(max_length=20, choices=ESTADOS_CUMPLIMIENTO, default='completo')
    fecha_subida = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Evidencia"
        verbose_name_plural = "Evidencias"

    def __str__(self):
        return f"Evidencia: {self.descripcion[:50]}"