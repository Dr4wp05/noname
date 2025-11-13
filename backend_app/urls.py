# Inacap-SGIT/backend_app/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# --- Creación del Router ---
# DefaultRouter es la herramienta de DRF que construye
# automáticamente las URLs de la API para nuestros ViewSets.
router = DefaultRouter()

# --- Registro de Endpoints ---
# Registramos nuestros ViewSets con el router.
# El router se encarga de generar todas las rutas CRUD.

# Sintaxis: router.register('url-prefix', ViewSet, 'basename')

# 1. API de Activos (El núcleo)
router.register(r'activos', views.ActivoViewSet, basename='activo')

# 2. API de Catálogos (Para el CRUD de "etiquetas" del Gestor)
router.register(r'roles', views.RolViewSet, basename='rol')
router.register(r'departamentos', views.DepartamentoViewSet, basename='departamento')
router.register(r'empresas', views.EmpresaViewSet, basename='empresa')
router.register(r'tipos-activo', views.TipoActivoViewSet, basename='tipoactivo')
router.register(r'marcas', views.MarcaViewSet, basename='marca')
router.register(r'proveedores', views.ProveedorViewSet, basename='proveedor')
router.register(r'estados-activo', views.EstadoActivoViewSet, basename='estadoactivo')
router.register(r'componentes', views.ComponenteViewSet, basename='componente')
router.register(r'tipos-documento', views.TipoDocumentoViewSet, basename='tipodocumento')
router.register(r'modelos', views.ModeloViewSet, basename='modelo')

# 3. API de Administración (Para el Admin Nivel 3)
router.register(r'usuarios', views.UsuarioViewSet, basename='usuario')


# --- Definición final de URLs ---
# Finalmente, le decimos a Django que use las URLs generadas por el router.
urlpatterns = [
    path('', include(router.urls)),
]