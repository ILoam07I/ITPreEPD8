from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Cualquier ruta que empiece por 'blog/' será gestionada por la propia app
    path('blog/', include('blog.urls', namespace='blog')),
]