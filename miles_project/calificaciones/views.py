# calificaciones/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
import datetime

# Importaciones de modelos y formularios
from .models import Calificacion, ArchivoMasivo, Auditoria
from .forms import CalificacionForm 


# ----------------------------------------------------------------------
# 1. VISTA DASHBOARD (INICIO)
# ----------------------------------------------------------------------
@login_required
def dashboard_view(request):
    # Recuperar datos para los contadores
    pendientes_validacion = Calificacion.objects.filter(estado='pendiente').count()
    
    # Cargas recientes (últimas 24h)
    cargas_recientes = ArchivoMasivo.objects.filter(
        fecha_carga__gte=timezone.now() - datetime.timedelta(hours=24)
    ).count()

    errores_simulados = 7 # Valor fijo por simplicidad
    listado_calificaciones = Calificacion.objects.order_by('-fecha_registro')[:10]
    total_calificaciones = Calificacion.objects.count()

    context = {
        'pendientes_validacion': pendientes_validacion,
        'cargas_recientes': cargas_recientes,
        'errores_simulados': errores_simulados,
        'listado_calificaciones': listado_calificaciones,
        'total_calificaciones': total_calificaciones,
        'usuario': request.user,
    }
    return render(request, 'calificaciones/dashboard.html', context)


# ----------------------------------------------------------------------
# 2. VISTA CREAR CALIFICACIÓN (C de CRUD)
# ----------------------------------------------------------------------
@login_required
def crear_calificacion(request):
    if request.method == 'POST':
        form = CalificacionForm(request.POST)
        if form.is_valid():
            # Guardar la calificación sin comitear para asignar el usuario
            calificacion = form.save(commit=False)
            calificacion.usuario = request.user
            calificacion.save()

            # Registrar la acción en Auditoria
            Auditoria.objects.create(
                usuario=request.user,
                accion='CREAR',
                detalle=f'Creación de nueva calificación con ID: {calificacion.id} y monto: {calificacion.monto}'
            )

            # Redirigir al dashboard
            return redirect('dashboard')
    else:
        # Si es GET, mostrar formulario vacío
        form = CalificacionForm()

    context = {'form': form, 'titulo': 'Nueva Calificación'}
    return render(request, 'calificaciones/calificacion_form.html', context)


# ----------------------------------------------------------------------
# 3. VISTA VER CALIFICACIÓN (R de CRUD)
# ----------------------------------------------------------------------
@login_required
def ver_calificacion(request, pk):
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    # Recuperar registros de auditoría que mencionen la ID para mostrar historial
    context = {
        'calificacion': calificacion,
        'registros_auditoria': Auditoria.objects.filter(detalle__icontains=f'ID: {pk}').order_by('-fecha')[:5]
    }
    return render(request, 'calificaciones/calificacion_detalle.html', context)


# ----------------------------------------------------------------------
# 4. VISTA EDITAR CALIFICACIÓN (U de CRUD)
# ----------------------------------------------------------------------
@login_required
def editar_calificacion(request, pk):
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    if request.method == 'POST':
        form = CalificacionForm(request.POST, instance=calificacion)
        if form.is_valid():
            form.save()
            
            # Registrar en Auditoria
            Auditoria.objects.create(
                usuario=request.user,
                accion='ACTUALIZAR',
                detalle=f'Actualización de calificación ID: {pk}. Monto nuevo: {calificacion.monto}'
            )

            return redirect('dashboard')
    else:
        # Si es GET, cargar el formulario con los datos existentes
        form = CalificacionForm(instance=calificacion)

    context = {'form': form, 'titulo': f'Editar Calificación C-{pk:04d}', 'calificacion_id': pk}
    # Reutiliza la misma plantilla de formulario
    return render(request, 'calificaciones/calificacion_form.html', context)


# ----------------------------------------------------------------------
# 5. VISTA ELIMINAR CALIFICACIÓN (D de CRUD)
# ----------------------------------------------------------------------
@login_required
def eliminar_calificacion(request, pk):
    calificacion = get_object_or_404(Calificacion, pk=pk)
    
    if request.method == 'POST':
        # Registrar en Auditoria antes de eliminar
        Auditoria.objects.create(
            usuario=request.user,
            accion='ELIMINAR',
            detalle=f'Eliminación de calificación ID: {pk} con Monto: {calificacion.monto}'
        )
        
        calificacion.delete()
        return redirect('dashboard')
        
    context = {'calificacion': calificacion}
    return render(request, 'calificaciones/calificacion_confirm_delete.html', context)