from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import Empresa, Estudiante, Practica, Actividad, Evidencia
from django.contrib.auth.models import User

def index(request):
    context = {}
    if request.user.is_authenticated:
        if request.user.is_staff:
            context['total_empresas'] = Empresa.objects.filter(activa=True).count()
            context['total_estudiantes'] = Estudiante.objects.count()
            context['total_practicas'] = Practica.objects.count()
            context['practicas_activas'] = Practica.objects.filter(estado='en_curso').count()
        else:
            try:
                estudiante = request.user.estudiante
                context['tiene_perfil'] = True
                context['mis_practicas'] = Practica.objects.filter(estudiante=estudiante)
            except Estudiante.DoesNotExist:
                context['tiene_perfil'] = False
    
    return render(request, 'practicas/index.html', context)

@staff_member_required
def dashboard_admin(request):
    """Dashboard exclusivo para administradores"""
    context = {
        'empresas': Empresa.objects.all().order_by('-fecha_registro')[:5],
        'estudiantes': Estudiante.objects.all().order_by('-id')[:5],
        'practicas_recientes': Practica.objects.all().order_by('-fecha_creacion')[:10],
        'total_empresas': Empresa.objects.count(),
        'total_estudiantes': Estudiante.objects.count(),
        'total_practicas': Practica.objects.count(),
        'practicas_pendientes': Practica.objects.filter(estado='pendiente').count(),
        'practicas_en_curso': Practica.objects.filter(estado='en_curso').count(),
        'practicas_finalizadas': Practica.objects.filter(estado='finalizada').count(),
    }
    return render(request, 'practicas/dashboard_admin.html', context)

@staff_member_required
def lista_todas_practicas(request):
    """Ver todas las prácticas (solo admin)"""
    practicas = Practica.objects.all().select_related('estudiante', 'empresa').order_by('-fecha_creacion')
    return render(request, 'practicas/admin_lista_practicas.html', {'practicas': practicas})

@staff_member_required
def lista_estudiantes(request):
    """Ver todos los estudiantes (solo admin)"""
    estudiantes = Estudiante.objects.all().select_related('user')
    return render(request, 'practicas/admin_lista_estudiantes.html', {'estudiantes': estudiantes})

@login_required
def mis_practicas(request):

    if request.user.is_staff:
        return redirect('lista_todas_practicas')
    
    try:
        estudiante = request.user.estudiante
        practicas = Practica.objects.filter(estudiante=estudiante)
        return render(request, 'practicas/mis_practicas.html', {'practicas': practicas})
    except Estudiante.DoesNotExist:
        messages.error(request, 'No tienes un perfil de estudiante')
        return redirect('index')

@login_required
def detalle_practica(request, practica_id):
    practica = get_object_or_404(Practica, id=practica_id)
    
  
    if not request.user.is_staff and practica.estudiante.user != request.user:
        messages.error(request, 'No tienes permiso para ver esta práctica')
        return redirect('mis_practicas')
    
    actividades = practica.actividades.all()
    return render(request, 'practicas/detalle_practica.html', {
        'practica': practica,
        'actividades': actividades
    })

@login_required
def crear_actividad(request, practica_id):
    practica = get_object_or_404(Practica, id=practica_id)
    
   
    if not request.user.is_staff and practica.estudiante.user != request.user:
        messages.error(request, 'No tienes permiso para agregar actividades a esta práctica')
        return redirect('mis_practicas')
    
    if request.method == 'POST':
        titulo = request.POST.get('titulo')
        descripcion = request.POST.get('descripcion')
        fecha_realizacion = request.POST.get('fecha_realizacion')
        horas_trabajadas = request.POST.get('horas_trabajadas')
        
        actividad = Actividad(
            practica=practica,
            titulo=titulo,
            descripcion=descripcion,
            fecha_realizacion=fecha_realizacion,
            horas_trabajadas=horas_trabajadas
        )
        
        try:
            actividad.full_clean()
            actividad.save()
            messages.success(request, 'Actividad creada exitosamente')
            return redirect('detalle_practica', practica_id=practica.id)
        except ValidationError as e:
            messages.error(request, str(e))
    
    return render(request, 'practicas/crear_actividad.html', {'practica': practica})

@login_required
def subir_evidencia(request, actividad_id):
    actividad = get_object_or_404(Actividad, id=actividad_id)
    
    # Verificar permisos
    if not request.user.is_staff and actividad.practica.estudiante.user != request.user:
        messages.error(request, 'No tienes permiso para subir evidencias a esta actividad')
        return redirect('mis_practicas')
    
    if request.method == 'POST':
        descripcion = request.POST.get('descripcion')
        estado_cumplimiento = request.POST.get('estado_cumplimiento')
        archivo = request.FILES.get('archivo')
        
        evidencia = Evidencia(
            actividad=actividad,
            descripcion=descripcion,
            estado_cumplimiento=estado_cumplimiento,
            archivo=archivo
        )
        evidencia.save()
        messages.success(request, 'Evidencia subida exitosamente')
        return redirect('detalle_practica', practica_id=actividad.practica.id)
    
    return render(request, 'practicas/subir_evidencia.html', {'actividad': actividad})

@login_required
def lista_empresas(request):
    empresas = Empresa.objects.filter(activa=True)
    return render(request, 'practicas/lista_empresas.html', {'empresas': empresas})