from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from taggit.managers import TaggableManager

class PublicadoManager(models.Manager):
    def get_queryset(self):
        # Sobrescribe el queryset base para que filtre por defecto
        return super().get_queryset().filter(estado=Articulo.Estado.PUBLICADO)

class Articulo(models.Model):
    # Campos para título y cuerpo
    titulo = models.CharField(max_length=250)
    cuerpo = models.TextField()
    
    # El manager de tags (gestiona la relación Many-to-Many automáticamente)
    tags = TaggableManager()

    # Campo para la URL amigable (ej: titulo-del-articulo)
    slug = models.SlugField(max_length=250)

    # Relación con el Autor (Usuario)
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='articulos_blog'
    )

    # Fechas de control
    publicado = models.DateTimeField(default=timezone.now)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    # Enumeración para el estado del artículo
    class Estado(models.TextChoices):
        BORRADOR = 'B', 'Borrador'
        PUBLICADO = 'P', 'Publicado'

    # Estado del artículo (Borrador por defecto)
    estado = models.CharField(
        max_length=1,
        choices=Estado.choices,
        default=Estado.BORRADOR
    )

    # Mantener el manager original para el resto de consultas
    objects = models.Manager()
    # Añadir nuestro manager específico para “publicados”
    publicados = PublicadoManager()

    # Define algunos metadatos del modelo, ayudando a gestionar algunas opciones para interactuar con el
    class Meta:
        ordering = ['-publicado'] # Orden descendente (más nuevos primero)
        indexes = [
            models.Index(fields=['-publicado']), # Índice para optimizar consultas
        ]       
        # Opcional: Nombres legibles en el panel de administracion
        verbose_name = 'Artículo'
        verbose_name_plural = 'Artículos'

    def get_absolute_url(self):
    # Genera la URL dinámicamente usando el nombre de la ruta definida en urls.py
        return reverse('blog:detalle_articulo', args=[self.id])

    # Esto le dice a Python cómo se debe representar el objeto cuando se convierte a texto
    def __str__(self):
        return self.titulo

class Comentario(models.Model):
    articulo = models.ForeignKey(Articulo, on_delete=models.CASCADE, related_name='comentarios')
    nombre = models.CharField(max_length=80)
    email = models.EmailField()
    cuerpo = models.TextField()
    creado = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['creado']
        indexes = [models.Index(fields=['creado']),]
    
    def __str__(self):
        return f'Comentario de {self.nombre} en {self.articulo}'