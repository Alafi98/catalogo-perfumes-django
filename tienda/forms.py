from django import forms
from .models import Perfume, Marca

INPUT_CLASS = (
    'w-full px-4 py-2.5 rounded-xl border border-stone-200 bg-stone-50 '
    'text-stone-900 text-sm focus:outline-none focus:ring-2 '
    'focus:ring-stone-900 focus:bg-white transition'
)

class MarcaForm(forms.ModelForm):
    class Meta:
        model = Marca
        fields = ['nombre']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': INPUT_CLASS,
                'placeholder': 'Ej: Dior, Carolina Herrera, Lattafa...'
            })
        }

class PerfumeForm(forms.ModelForm):
    class Meta:
        model = Perfume
        fields = ['nombre', 'marca', 'descripcion', 'precio', 'stock']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': INPUT_CLASS,
                'placeholder': 'Ej: Sauvage Eau de Parfum'
            }),
            'marca': forms.Select(attrs={
                'class': INPUT_CLASS
            }),
            'descripcion': forms.Textarea(attrs={
                'class': INPUT_CLASS,
                'rows': 4,
                'placeholder': 'Notas olfativas, tamaño (ml), ocasión ideal...'
            }),
            'precio': forms.NumberInput(attrs={
                'class': INPUT_CLASS,
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'stock': forms.NumberInput(attrs={
                'class': INPUT_CLASS,
                'min': '0',
                'placeholder': '0'
            }),
        }