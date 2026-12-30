from urllib.parse import quote
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Perfume, ImagenPerfume, Marca
from .forms import PerfumeForm, MarcaForm

# 1. Catálogo principal
def catalogo(request):
    perfumes = Perfume.objects.select_related('marca').prefetch_related('imagenes').all()
    marcas = Marca.objects.all().order_by('nombre')

    busqueda = request.GET.get('q', '').strip()
    marca_id = request.GET.get('marca', '').strip()

    if busqueda:
        perfumes = perfumes.filter(
            Q(nombre__icontains=busqueda) | Q(marca__nombre__icontains=busqueda)
        )

    if marca_id:
        perfumes = perfumes.filter(marca_id=marca_id)

    return render(request, 'tienda/catalogo.html', {
        'perfumes': perfumes,
        'marcas': marcas,
        'busqueda': busqueda,
        'marca_seleccionada': marca_id,
    })

# 2. Crear nuevo perfume y marca (protegido para que solo el admin/usuario logueado agregue)
@login_required
def crear_marca(request):
    if request.method == 'POST':
        form = MarcaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Marca creada correctamente.')
            return redirect('crear_perfume')  # Te lleva directo a crear el perfume
    else:
        form = MarcaForm()

    return render(request, 'tienda/crear-marca.html', {'form': form})


@login_required
def crear_perfume(request):
    if request.method == 'POST':
        form = PerfumeForm(request.POST)
        imagenes = request.FILES.getlist('imagenes') # 1. Obtiene la lista de fotos subidas

        if len(imagenes) > 3:
            messages.error(request, 'Solo puedes subir un máximo de 3 imágenes por perfume.')
            return render(request, 'tienda/crear_perfume.html', {'form': form})
        
        if form.is_valid():
            perfume = form.save() # 2. Guarda primero el perfume en la base de datos
            
            # 3. Guarda cada imagen asociada a ese perfume
            for img in imagenes:
                ImagenPerfume.objects.create(perfume=perfume, imagen=img)
                
            messages.success(request, 'Perfume agregado correctamente.')
            return redirect('catalogo')
    else:
        form = PerfumeForm()
    return render(request, 'tienda/crear_perfume.html', {'form': form})

# 3. Agregar al carrito
def agregar_al_carrito(request, perfume_id):
    perfume = get_object_or_404(Perfume, id=perfume_id)
    carrito = request.session.get('carrito', {})
    id_str = str(perfume.id)

    cantidad_actual = carrito.get(id_str, 0)
    if cantidad_actual + 1 <= perfume.stock:
        carrito[id_str] = cantidad_actual + 1
        request.session['carrito'] = carrito
        messages.success(request, f'Se agregó "{perfume.nombre}" al carrito.')
    else:
        messages.error(request, f'No hay suficiente stock de "{perfume.nombre}".')

    return redirect('catalogo')

# 4. Ver carrito
def ver_carrito(request):
    carrito = request.session.get('carrito', {})
    items = []
    total = 0

    for id_str, cantidad in carrito.items():
        perfume = get_object_or_404(
            Perfume.objects.select_related('marca').prefetch_related('imagenes'),
            id=int(id_str)
        )
        subtotal = perfume.precio * cantidad
        total += subtotal
        items.append({
            'perfume': perfume,
            'cantidad': cantidad,
            'subtotal': subtotal
        })

    return render(request, 'tienda/carrito.html', {'items': items, 'total': total})

# 5. Finalizar compra y descontar stock
def finalizar_compra(request):
    carrito = request.session.get('carrito', {})
    if not carrito:
        messages.error(request, 'Tu carrito está vacío.')
        return redirect('catalogo')

    lineas_pedido = [
        "¡Hola! Vengo de la tienda web y me gustaría confirmar el siguiente pedido:\n",
        "*Detalle de mi compra:*"
    ]
    total = 0

    for id_str, cantidad in carrito.items():
        perfume = get_object_or_404(Perfume, id=int(id_str))

        if perfume.stock >= cantidad:
            # Descontar stock
            perfume.stock -= cantidad
            perfume.save()

            # Calcular subtotal y agregar línea al mensaje
            subtotal = perfume.precio * cantidad
            total += subtotal
            lineas_pedido.append(
                f"• {cantidad}x {perfume.marca.nombre} - {perfume.nombre} (${subtotal:.2f})"
            )
        else:
            messages.error(request, f'Stock insuficiente para "{perfume.nombre}". Solo quedan {perfume.stock}.')
            return redirect('ver_carrito')

    # Total y cierre del mensaje
    lineas_pedido.append(f"\n*Total a pagar: ${total:.2f}*")
    lineas_pedido.append("\n¿Me confirmas disponibilidad para coordinar el pago y la entrega? ¡Gracias!")

    mensaje_texto = "\n".join(lineas_pedido)

    # Vaciar carrito
    request.session['carrito'] = {}

    # Número del negocio en formato internacional SIN el "+" ni espacios
    # Ejemplo para Venezuela: 584121234567
    numero_whatsapp = "584222303002"

    url_whatsapp = f"https://wa.me/{numero_whatsapp}?text={quote(mensaje_texto)}"
    return redirect(url_whatsapp)

# 6. Sumar una unidad desde el carrito
def sumar_al_carrito(request, perfume_id):
    perfume = get_object_or_404(Perfume, id=perfume_id)
    carrito = request.session.get('carrito', {})
    id_str = str(perfume.id)

    if id_str in carrito:
        if carrito[id_str] + 1 <= perfume.stock:
            carrito[id_str] += 1
            request.session['carrito'] = carrito
        else:
            messages.error(request, f'Solo quedan {perfume.stock} unidades de "{perfume.nombre}".')

    return redirect('ver_carrito')


# 7. Restar una unidad desde el carrito
def restar_del_carrito(request, perfume_id):
    carrito = request.session.get('carrito', {})
    id_str = str(perfume_id)

    if id_str in carrito:
        if carrito[id_str] > 1:
            carrito[id_str] -= 1
        else:
            del carrito[id_str]  # Si llega a 0, se elimina del carrito
        request.session['carrito'] = carrito

    return redirect('ver_carrito')


# 8. Eliminar un producto completo del carrito
def eliminar_del_carrito(request, perfume_id):
    carrito = request.session.get('carrito', {})
    id_str = str(perfume_id)

    if id_str in carrito:
        del carrito[id_str]
        request.session['carrito'] = carrito
        messages.success(request, 'Producto eliminado del carrito.')

    return redirect('ver_carrito')

# 9. Detalle de un perfume con galería de hasta 3 imágenes
def detalle_perfume(request, perfume_id):
    perfume = get_object_or_404(
        Perfume.objects.select_related('marca').prefetch_related('imagenes'),
        id=perfume_id
    )
    imagenes = perfume.imagenes.all()[:3]  # Aseguramos máximo 3
    return render(request, 'tienda/detalle_perfume.html', {
        'perfume': perfume,
        'imagenes': imagenes,
    })

# Editar perfume existente (solo usuarios autenticados)
@login_required
def editar_perfume(request, perfume_id):
    perfume = get_object_or_404(Perfume.objects.prefetch_related('imagenes'), id=perfume_id)
    imagenes_actuales = perfume.imagenes.all()

    if request.method == 'POST':
        form = PerfumeForm(request.POST, instance=perfume)
        nuevas_imagenes = request.FILES.getlist('imagenes')

        if imagenes_actuales.count() + len(nuevas_imagenes) > 3:
            messages.error(
                request,
                f'Este perfume ya tiene {imagenes_actuales.count()} foto(s). Solo puedes tener un máximo de 3.'
            )
            return render(request, 'tienda/editar_perfume.html', {
                'form': form,
                'perfume': perfume,
                'imagenes_actuales': imagenes_actuales,
            })

        if form.is_valid():
            form.save()
            for img in nuevas_imagenes:
                ImagenPerfume.objects.create(perfume=perfume, imagen=img)
            messages.success(request, f'"{perfume.nombre}" actualizado correctamente.')
            return redirect('detalle_perfume', perfume_id=perfume.id)
    else:
        form = PerfumeForm(instance=perfume)

    return render(request, 'tienda/editar_perfume.html', {
        'form': form,
        'perfume': perfume,
        'imagenes_actuales': imagenes_actuales,
    })


# Eliminar una foto individual desde la edición
@login_required
def eliminar_imagen(request, imagen_id):
    imagen = get_object_or_404(ImagenPerfume, id=imagen_id)
    perfume_id = imagen.perfume.id
    if request.method == 'POST':
        imagen.imagen.delete(save=False)  # Borra el archivo del disco
        imagen.delete()
        messages.success(request, 'Imagen eliminada.')
    return redirect('editar_perfume', perfume_id=perfume_id)


# Eliminar perfume completo con confirmación
@login_required
def eliminar_perfume(request, perfume_id):
    perfume = get_object_or_404(Perfume, id=perfume_id)
    if request.method == 'POST':
        nombre = perfume.nombre
        # Opcional: borrar archivos físicos de sus imágenes
        for img in perfume.imagenes.all():
            img.imagen.delete(save=False)
        perfume.delete()
        messages.success(request, f'Perfume "{nombre}" eliminado del catálogo.')
        return redirect('catalogo')

    return render(request, 'tienda/eliminar_perfume.html', {'perfume': perfume})