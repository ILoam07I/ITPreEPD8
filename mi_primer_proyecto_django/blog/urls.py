from django.urls import path, include
from . import views

# Definición del espacio de nombres para la app (útil para organizar URLs)
app_name = 'blog'

urlpatterns = [
    # Permite registrar usuarios y usuarias del blog
    path('registro/', views.registro, name='registro'),

    # Carga todas las URLs de autenticación de Django (login, logout, etc.)
    path('cuenta/', include('django.contrib.auth.urls')),

    # Ruta para el listado (ej: /blog/)
    path('', views.lista_articulos, name='lista_articulos'),

    # Ruta para el listado filtrado por etiquetas (ej: /blog/tag/python)
    path('tag/<slug:tag_slug>/', views.lista_articulos, name='lista_articulos_por_tag'),

    # Ruta para el detalle (ej: /blog/1/)
    # <int:id> convertidor de ruta: captura un número entero y lo pasa como argumento 'id' a la vista
    path('<int:id>/', views.detalle_articulo, name='detalle_articulo'),

    # Ruta para el compartir un artículo (ej: /blog/1/compartir)
    path('<int:articulo_id>/compartir/', views.compartir_articulo, name='compartir_articulo'),

    # Ruta para realizar un comentario en un artículo (ej: /blog/1/comentario)
    path('<int:articulo_id>/comentario/', views.publicar_comentario, name='publicar_comentario'),

    # Ruta para buscar un término en el título o el cuerpo de un artículo (ej: blog/buscar/?q=term)
    path('buscar/', views.buscar_articulo, name='buscar_articulo'),
]