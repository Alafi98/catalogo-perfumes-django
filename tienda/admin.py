from django.contrib import admin
from .models import Marca, Perfume, ImagenPerfume

class ImagenPerfumeInline(admin.TabularInline):
    model = ImagenPerfume
    extra = 1
    max_num = 3  # Límite de 3 en el panel admin

@admin.register(Perfume)
class PerfumeAdmin(admin.ModelAdmin):
    inlines = [ImagenPerfumeInline]
    list_display = ('nombre', 'marca', 'precio', 'stock')

admin.site.register(Marca)

