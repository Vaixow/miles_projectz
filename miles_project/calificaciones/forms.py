# calificaciones/forms.py
from django import forms
from .models import Calificacion

class CalificacionForm(forms.ModelForm):
    class Meta:
        model = Calificacion
        # Excluimos 'estado' y 'fecha_registro' para que Django use los valores por defecto
        # y 'usuario' porque lo asignaremos automáticamente en la vista.
        fields = ['monto', 'factor']
        # Opcional: Personalizar etiquetas
        labels = {
            'monto': 'Monto (CLP)',
            'factor': 'Factor de Multiplicación',
        }
        widgets = {
            'monto': forms.NumberInput(attrs={'class': 'form-control'}),
            'factor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }