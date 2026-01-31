from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('mis-practicas/', views.mis_practicas, name='mis_practicas'),
    path('practica/<int:practica_id>/', views.detalle_practica, name='detalle_practica'),
    path('practica/<int:practica_id>/actividad/nueva/', views.crear_actividad, name='crear_actividad'),
    path('actividad/<int:actividad_id>/evidencia/', views.subir_evidencia, name='subir_evidencia'),
    path('empresas/', views.lista_empresas, name='lista_empresas'),
    
    
    path('admin-dashboard/', views.dashboard_admin, name='dashboard_admin'),
    path('admin/practicas/', views.lista_todas_practicas, name='lista_todas_practicas'),
    path('admin/estudiantes/', views.lista_estudiantes, name='lista_estudiantes'),
]