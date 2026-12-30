def carrito_contador(request):
    carrito = request.session.get('carrito', {})
    # Suma todas las cantidades (ej. 2 Sauvage + 1 212 VIP = 3)
    total_items = sum(carrito.values())
    return {'carrito_total_items': total_items}