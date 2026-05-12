from django import template
from ..models import Articulo

register = template.Library()

# Simple tag: devuelve el número total de artículos publicados
@register.simple_tag
def total_articulos():
    return Articulo.publicados.count()
# Inclusion tag: recupera los últimos artículos y los renderiza con una sub-plantilla

@register.inclusion_tag('blog/articulo/ultimos_articulos.html')
def mostrar_ultimos_articulos(count=5):
    ultimos_articulos = Articulo.publicados.order_by('-publicado')[:count]
    return {'ultimos_articulos': ultimos_articulos}