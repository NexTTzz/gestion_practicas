from django.contrib import admin
from .models import Empresa, Estudiante, Practica, Actividad, Evidencia

@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'rut', 'telefono', 'email', 'activa']
    list_filter = ['activa', 'fecha_registro']
    search_fields = ['nombre', 'rut', 'email']

@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = ['get_nombre', 'rut', 'carrera', 'telefono']
    search_fields = ['user__first_name', 'user__last_name', 'rut']
    
    def get_nombre(self, obj):
        return obj.user.get_full_name()
    get_nombre.short_description = 'Nombre'

@admin.register(Practica)
class PracticaAdmin(admin.ModelAdmin):
    list_display = ['estudiante', 'empresa', 'fecha_inicio', 'fecha_termino', 'estado']
    list_filter = ['estado', 'fecha_inicio']
    search_fields = ['estudiante__user__first_name', 'empresa__nombre']
    date_hierarchy = 'fecha_inicio'

@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'practica', 'fecha_realizacion', 'horas_trabajadas']
    list_filter = ['fecha_realizacion']
    search_fields = ['titulo', 'descripcion']
    date_hierarchy = 'fecha_realizacion'

@admin.register(Evidencia)
class EvidenciaAdmin(admin.ModelAdmin):
    list_display = ['descripcion', 'actividad', 'estado_cumplimiento', 'fecha_subida']
    list_filter = ['estado_cumplimiento', 'fecha_subida']
    search_fields = ['descripcion']