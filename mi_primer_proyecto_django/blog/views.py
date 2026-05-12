from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import render, get_object_or_404
from django.core.mail import send_mail
from django.views.decorators.http import require_POST
from taggit.models import Tag
from django.db.models import Q
from django.contrib.auth.decorators import login_required

from .models import Articulo
from .forms import FormularioEmailArticulo
from .forms import FormularioEmailArticulo, FormularioComentario, FormularioRegistro

# Vista para el listado de artículos
def lista_articulos(request, tag_slug=None):
    # Usas el manager personalizado 'publicados' que creaste en la EPD 02 para traer todos los artículos
    lista_completa_articulos = Articulo.publicados.all()
    tag = None

    # Si se ha especificado una etiqueta, se debe filtrar
    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        # Se filtran los artículos que contengan esa etiqueta específica
        lista_completa_articulos = lista_completa_articulos.filter(tags__in=[tag])

    # Instancias el Paginator (a 4 artículos por página, por ejemplo)
    paginador = Paginator(lista_completa_articulos, 4)
    numero_pagina = request.GET.get('page', 1)

    try:
        articulos = paginador.page(numero_pagina)
    except PageNotAnInteger:
        # Si page no es un entero, entregar la primera página
        articulos = paginador.page(1)
    except EmptyPage:
        # Si page está fuera de rango, entregar la última página
        articulos = paginador.page(numero_pagina.num_pages)

    return render(request, 'blog/articulo/lista.html', {'articulos': articulos, 'tag': tag})

# Vista para el detalle de un artículo
def detalle_articulo(request, id):
    # Se intenta recuperar el artículo por ID. Si no existe, lanza un error 404 automáticamente.
    articulo = get_object_or_404(Articulo, id=id, estado=Articulo.Estado.PUBLICADO)

    # Lista de comentarios activos
    comentarios = articulo.comentarios.filter(activo=True)
    form = FormularioComentario()

    return render(request, 'blog/articulo/detalle.html', {'articulo': articulo, 
                                                          'comentarios': comentarios, 
                                                          'form': form})

# Vista para compartir un artículo por correo electrónico
def compartir_articulo(request, articulo_id):
    # Recuperar el artículo por ID y asegurar que está publicado
    articulo = get_object_or_404(Articulo, id=articulo_id, estado=Articulo.Estado.PUBLICADO)
    enviado = False

    if request.method == 'POST':
        # El formulario fue enviado (Bound form)
        form = FormularioEmailArticulo(request.POST)
    
        if form.is_valid():
            # Validación exitosa: recuperamos los datos limpios
            cd = form.cleaned_data

            # Construimos el enlace absoluto al artículo
            # (Requiere definir get_absolute_url en el modelo, ver nota abajo)
            url_articulo = request.build_absolute_uri(articulo.get_absolute_url())

            asunto = f"{cd['nombre']} te recomienda leer {articulo.titulo}"
            mensaje = f"Lee {articulo.titulo} en {url_articulo}\n\n" \
                f"Comentarios de {cd['nombre']}: {cd['comentario']}"
            
        # Enviamos el email usando el remitente del formulario como 'From'
        # Nota: Algunos servidores SMTP fuerzan el 'From' al usuario autenticado.
        send_mail(asunto, mensaje, cd['remitente'], [cd['destinatario']])
        enviado = True

    else:
        # Petición GET: mostramos el formulario vacío (Unbound form)
        form = FormularioEmailArticulo()

    return render(request, 'blog/articulo/compartir.html', {
        'articulo': articulo,
        'form': form,
        'enviado': enviado
    })

@login_required
@require_POST
def publicar_comentario(request, articulo_id):
    articulo = get_object_or_404(Articulo, id=articulo_id, estado=Articulo.Estado.PUBLICADO)
    comentario = None

    # Rellenamos el formulario con los datos recibidos (POST)
    form = FormularioComentario(data=request.POST)

    if form.is_valid():
        # Creamos el objeto pero sin guardar en BD todavía
        comentario = form.save(commit=False)
        # Asignamos el artículo al comentario
        comentario.articulo = articulo
        # Asignar el nombre y email de la persona logueada (antes se recibía desde el formulario)
        comentario.nombre = request.user.username
        comentario.email = request.user.email
        # Guardamos definitivamente
        comentario.save()

    return render(request, 'blog/articulo/comentario.html', {'articulo': articulo, 
                                                             'form': form, 
                                                             'comentario': comentario})

def buscar_articulo(request):
    query = request.GET.get('q')
    resultados = []

    if query:
        # Buscamos coincidencias en titulo O cuerpo
        resultados = Articulo.publicados.filter(Q(titulo__icontains=query) | Q(cuerpo__icontains=query))

    return render(request, 'blog/articulo/busqueda.html', {'query': query, 'resultados': resultados})

def registro(request):
    if request.method == 'POST':
        form_registro = FormularioRegistro(request.POST)
    
        if form_registro.is_valid():
            # Creas el objeto en memoria, estableces la contraseña (con el hash seguro) y lo guardas
            nueva_cuenta = form_registro.save(commit=False)
            nueva_cuenta.set_password(form_registro.cleaned_data['password'])
            nueva_cuenta.save()
            return render(request, 'blog/registro_completado.html', {'nueva_cuenta': nueva_cuenta})
    
    else:
        form_registro = FormularioRegistro()
    
    return render(request, 'blog/registro.html', {'form_registro': form_registro})