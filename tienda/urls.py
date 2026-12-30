from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.catalogo, name='catalogo'),
    path('nueva-marca/', views.crear_marca, name='crear_marca'),
    path('nuevo/', views.crear_perfume, name='crear_perfume'),
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:perfume_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/sumar/<int:perfume_id>/', views.sumar_al_carrito, name='sumar_al_carrito'),
    path('carrito/restar/<int:perfume_id>/', views.restar_del_carrito, name='restar_del_carrito'),
    path('carrito/eliminar/<int:perfume_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('carrito/finalizar/', views.finalizar_compra, name='finalizar_compra'),
    path('perfume/<int:perfume_id>/', views.detalle_perfume, name='detalle_perfume'),
    path('perfume/<int:perfume_id>/editar/', views.editar_perfume, name='editar_perfume'),
    path('perfume/<int:perfume_id>/eliminar/', views.eliminar_perfume, name='eliminar_perfume'),
    path('imagen/<int:imagen_id>/eliminar/', views.eliminar_imagen, name='eliminar_imagen'),

    # Rutas de autenticación
    path('login/', auth_views.LoginView.as_view(
        template_name='tienda/login.html',
        redirect_authenticated_user=True
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]

