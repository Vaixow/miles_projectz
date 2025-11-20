# calificaciones/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'), # Ruta para la página principal
    path('nueva-calificacion/', views.crear_calificacion, name='crear_calificacion'),
]