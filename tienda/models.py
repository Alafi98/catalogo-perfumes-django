from django.db import models

class Marca(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre

class Perfume(models.Model):
    nombre = models.CharField(max_length=150)
    marca = models.ForeignKey(Marca, on_delete=models.PROTECT, related_name='perfumes')
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.marca.nombre} - {self.nombre}"

class ImagenPerfume(models.Model):
    perfume = models.ForeignKey(Perfume, on_delete=models.CASCADE, related_name='imagenes')
    imagen = models.ImageField(upload_to='perfumes/')

    def __str__(self):
        return f"Imagen de {self.perfume.nombre}"
