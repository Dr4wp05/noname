# Inacap-SGIT/backend_app/views.py

from rest_framework import viewsets, permissions
from .models import (
    Usuario, Rol, Departamento, Empresa, TipoActivo, 
    Marca, Proveedor, EstadoActivo, Componente, TipoDocumento,
    Compra, Activo, ActivoEspecificacion, Documento, Modelo
)
from .serializers import (
    UsuarioSerializer, RolSerializer, DepartamentoSerializer, EmpresaSerializer, 
    TipoActivoSerializer, MarcaSerializer, ProveedorSerializer, 
    EstadoActivoSerializer, ComponenteSerializer, TipoDocumentoSerializer,
    ActivoListSerializer, ActivoDetailSerializer, ModeloSerializer, ActivoWriteSerializer # Importamos los dos serializers de Activo
)

# --- SECCIÓN 1: VIEWSETS DE ACTIVOS (El Núcleo) ---

class ActivoViewSet(viewsets.ModelViewSet):
    """
    Este ViewSet proporciona la API CRUD completa para los Activos.
    Maneja:
    - GET /activos/ (Listar)
    - POST /activos/ (Crear)
    - GET /activos/{uuid}/ (Ver Detalle)
    - PUT /activos/{uuid}/ (Actualizar completo)
    - PATCH /activos/{uuid}/ (Actualizar parcial)
    - DELETE /activos/{uuid}/ (Borrar)
    """
    
    # 1. Definimos el conjunto de datos base
    queryset = Activo.objects.all().order_by('-creado_en')
    
    # 2. Permisos: Solo usuarios autenticados pueden acceder
    permission_classes = [permissions.IsAuthenticated]
    
    # 3. Importante: Le decimos a DRF que use 'uuid' para las URLs, no el 'id'
    lookup_field = 'uuid' 

    # 4. Magia: Usamos el serializer ligero o el pesado según la acción
    
    def get_serializer_class(self):
        # Si la acción es LEER una lista...
        if self.action == 'list':
            return ActivoListSerializer # ...usa el serializer LIGERO.
        
        # Si la acción es LEER un detalle...
        if self.action == 'retrieve':
            return ActivoDetailSerializer # ...usa el serializer PESADO (de solo lectura).
        
        # Si la acción es ESCRIBIR (Crear, Actualizar, Actualizar Parcial)...
        if self.action in ['create', 'update', 'partial_update']:
            return ActivoWriteSerializer # ...usa el serializer DE ESCRITURA (que acepta IDs).
        
        # Como fallback, devuelve el de detalle
        return ActivoDetailSerializer

class ModeloViewSet(viewsets.ModelViewSet):
    """
    API endpoint para el catálogo de Modelos.
    """
    queryset = Modelo.objects.all()
    serializer_class = ModeloSerializer
    permission_classes = [permissions.IsAuthenticated]
# --- SECCIÓN 2: VIEWSETS DE CATÁLOGOS ---
# Estos son los endpoints para tu "CRUD de Etiquetas".
# El rol 'Gestor' (Nivel 2) usará esto para poblar los <select> del frontend.

class RolViewSet(viewsets.ModelViewSet):
    queryset = Rol.objects.all()
    serializer_class = RolSerializer
    permission_classes = [permissions.IsAuthenticated] # Más adelante lo cambiaremos a "Solo Admin"

class DepartamentoViewSet(viewsets.ModelViewSet):
    queryset = Departamento.objects.all()
    serializer_class = DepartamentoSerializer
    permission_classes = [permissions.IsAuthenticated]

class EmpresaViewSet(viewsets.ModelViewSet):
    queryset = Empresa.objects.all()
    serializer_class = EmpresaSerializer
    permission_classes = [permissions.IsAuthenticated]

class TipoActivoViewSet(viewsets.ModelViewSet):
    queryset = TipoActivo.objects.all()
    serializer_class = TipoActivoSerializer
    permission_classes = [permissions.IsAuthenticated]

class MarcaViewSet(viewsets.ModelViewSet):
    queryset = Marca.objects.all()
    serializer_class = MarcaSerializer
    permission_classes = [permissions.IsAuthenticated]

class ProveedorViewSet(viewsets.ModelViewSet):
    queryset = Proveedor.objects.all()
    serializer_class = ProveedorSerializer
    permission_classes = [permissions.IsAuthenticated]

class EstadoActivoViewSet(viewsets.ModelViewSet):
    queryset = EstadoActivo.objects.all()
    serializer_class = EstadoActivoSerializer
    permission_classes = [permissions.IsAuthenticated]

class ComponenteViewSet(viewsets.ModelViewSet):
    queryset = Componente.objects.all()
    serializer_class = ComponenteSerializer
    permission_classes = [permissions.IsAuthenticated]

class TipoDocumentoViewSet(viewsets.ModelViewSet):
    queryset = TipoDocumento.objects.all()
    serializer_class = TipoDocumentoSerializer
    permission_classes = [permissions.IsAuthenticated]


# --- SECCIÓN 3: VIEWSET DE USUARIOS ---
# Un endpoint especial para que el 'Administrador' (Nivel 3) gestione usuarios.

class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all().order_by('first_name')
    serializer_class = UsuarioSerializer
    permission_classes = [permissions.IsAuthenticated] # Más adelante lo cambiaremos a "Solo Admin"

# NOTA: Los ViewSets para 'Compra', 'Documento' y 'ActivoEspecificacion'
# generalmente no se exponen directamente, ya que se manejan "anidados"
# dentro del ActivoViewSet y CompraAdmin.