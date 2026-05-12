from django.contrib import admin
from .models import Articulo

@admin.register(Articulo)
class ArticuloAdmin(admin.ModelAdmin):
    # Columnas que se verán en la lista de artículos
    list_display = ['titulo', 'slug', 'autor', 'publicado', 'estado']

    # Filtros laterales para buscar rápidamente
    list_filter = ['estado', 'creado', 'publicado', 'autor']

    # Barra de búsqueda (busca en título y cuerpo)
    search_fields = ['titulo', 'cuerpo']

    # El slug se rellenará automáticamente al escribir el título
    prepopulated_fields = {'slug': ('titulo',)}

    # Widget especial para seleccionar el autor
    raw_id_fields = ['autor']

    # Navegación rápida por fechas
    date_hierarchy = 'publicado'

    # Ordenación por defecto
    ordering = ['estado', 'publicado']

    # Muestra el número de artículos en cada filtro (Novedad Django 5)
    show_facets = admin.ShowFacets.ALWAYS