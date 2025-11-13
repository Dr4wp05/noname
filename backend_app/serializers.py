# Inacap-SGIT/inventario/serializers.py

from rest_framework import serializers
from .models import (
    Usuario, Rol, Departamento, Empresa, TipoActivo, 
    Marca, Proveedor, EstadoActivo, Componente, TipoDocumento,
    Compra, Activo, ActivoEspecificacion, Documento, Modelo
)

# --- SECCIÓN 1: SERIALIZERS DE CATÁLOGOS (Simples) ---
# (Esta sección estaba perfecta)

class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rol
        fields = ['nivel', 'nombre']

class DepartamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Departamento
        fields = ['id', 'nombre']

class EmpresaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Empresa
        fields = ['id', 'nombre', 'rut']

class TipoActivoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoActivo
        fields = ['id', 'nombre']

class MarcaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Marca
        fields = ['id', 'nombre']

class ProveedorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proveedor
        fields = ['id', 'nombre', 'rut']

class EstadoActivoSerializer(serializers.ModelSerializer):
    class Meta:
        model = EstadoActivo
        fields = ['id', 'nombre']

class ComponenteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Componente
        fields = ['id', 'nombre']

class TipoDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoDocumento
        fields = ['id', 'nombre']

class ModeloSerializer(serializers.ModelSerializer):
    """
    Serializer para el catálogo de Modelos.
    Lo necesita el ActivoDetailSerializer y el ActivoForm.
    """
    class Meta:
        model = Modelo
        # Exponemos el 'marca' (ID) para que el formulario
        # sepa cómo filtrar.
        fields = ['id', 'nombre', 'marca']


# --- SECCIÓN 2: SERIALIZERS DE USUARIOS ---
# (Esta sección también estaba perfecta)

class UsuarioSerializer(serializers.ModelSerializer):
    rol = serializers.StringRelatedField()
    departamento = serializers.StringRelatedField()

    class Meta:
        model = Usuario
        fields = [
            'id', 'email', 'first_name', 'last_name', 'rut', 
            'rol', 'departamento', 'forzar_cambio_pass', 'is_active', 'is_staff'
        ]

# --- SECCIÓN 3: SERIALIZERS DE ACTIVOS (CORREGIDA) ---
# ¡El orden aquí importa!
# Definimos los serializers "anidados" (simples) PRIMERO.

class ActivoEspecificacionSerializer(serializers.ModelSerializer):
    """
    Un serializer anidado para mostrar las especificaciones (CPU, RAM).
    """
    componente = serializers.StringRelatedField() 
    
    class Meta:
        model = ActivoEspecificacion
        fields = ['componente', 'valor'] # Simple y limpio

# --- ¡ESTA ES LA CLASE QUE FALTABA! ---
class DocumentoSerializer(serializers.ModelSerializer):
    """
    Un serializer anidado para mostrar los PDFs (Facturas, Garantías).
    DEBE ESTAR DEFINIDO ANTES de ActivoDetailSerializer.
    """
    tipo_documento = serializers.StringRelatedField()

    class Meta:
        model = Documento
        fields = ['id', 'tipo_documento', 'archivo', 'validado', 'checksum']
# --- FIN DE LA CORRECCIÓN 1 ---
class ActivoWriteSerializer(serializers.ModelSerializer):
    """
    Serializer simple para ESCRIBIR (Crear/Actualizar) Activos.
    Acepta IDs simples (PrimaryKeyRelatedField) para las relaciones,
    que es exactamente lo que envía nuestro formulario de Vue.
    """
    # Hacemos que los FK acepten un simple ID
    tipo_activo = serializers.PrimaryKeyRelatedField(queryset=TipoActivo.objects.all())
    marca = serializers.PrimaryKeyRelatedField(queryset=Marca.objects.all())
    modelo = serializers.PrimaryKeyRelatedField(queryset=Modelo.objects.all())
    estado = serializers.PrimaryKeyRelatedField(queryset=EstadoActivo.objects.all())
    
    # Los FK opcionales deben permitir 'null'
    departamento_asignado = serializers.PrimaryKeyRelatedField(queryset=Departamento.objects.all(), allow_null=True, required=False)
    usuario_responsable = serializers.PrimaryKeyRelatedField(queryset=Usuario.objects.all(), allow_null=True, required=False)
    empresa_interna = serializers.PrimaryKeyRelatedField(queryset=Empresa.objects.all(), allow_null=True, required=False)
    compra = serializers.PrimaryKeyRelatedField(queryset=Compra.objects.all(), allow_null=True, required=False)

    class Meta:
        model = Activo
        # Lista de *todos* los campos que el formulario puede enviar
        # (El 'uuid' es read_only, así que no va aquí)
        fields = [
            'numero_serie', 
            'modelo', 
            'tipo_activo', 
            'marca', 
            'estado', 
            'compra',
            'departamento_asignado',
            'usuario_responsable',
            'empresa_interna',
            'fecha_fin_garantia',
        ]

# --- CORRECCIÓN 2: 'ActivoListSerializer' (sin duplicados) ---
class ActivoListSerializer(serializers.ModelSerializer):
    """
    **Serializer LIGERO para la VISTA DE LISTA.**
    (Corregido y sin duplicados)
    """
    tipo_activo = serializers.StringRelatedField()
    marca = serializers.StringRelatedField()
    estado = serializers.StringRelatedField()
    usuario_responsable = serializers.StringRelatedField()
    modelo = serializers.StringRelatedField() # ¡El campo que añadimos!

    class Meta:
        model = Activo
        fields = [
            'uuid', 
            'numero_serie', 
            'tipo_activo', 
            'marca', 
            'modelo',  # ¡Añadido!
            'estado', 
            'usuario_responsable'
        ]
# --- FIN DE LA CORRECCIÓN 2 ---


class ActivoDetailSerializer(serializers.ModelSerializer):
    """
    **Serializer COMPLETO para la VISTA DE DETALLE.**
    (Corregido para incluir 'modelo' y usar el 'DocumentoSerializer' correcto)
    """
    # --- Relaciones FK (convertidas a texto) ---
    tipo_activo = TipoActivoSerializer(read_only=True)
    marca = MarcaSerializer(read_only=True)
    modelo = ModeloSerializer(read_only=True) # ¡El serializer que nos faltaba!
    estado = EstadoActivoSerializer(read_only=True)
    usuario_responsable = UsuarioSerializer(read_only=True) 
    departamento_asignado = DepartamentoSerializer(read_only=True)
    empresa_interna = EmpresaSerializer(read_only=True)
    
    # --- Relación con Compra (Proveedor y Documentos) ---
    proveedor = serializers.StringRelatedField(source='compra.proveedor', read_only=True)
    id_factura = serializers.CharField(source='compra.id_factura', read_only=True)
    fecha_compra = serializers.DateField(source='compra.fecha_compra', read_only=True)
    rut_compra = serializers.CharField(source='compra.rut_compra', read_only=True)
    
    # --- Relaciones Anidadas (M2M / Inversas) ---
    especificaciones = ActivoEspecificacionSerializer(many=True, read_only=True)
    
    # --- CORRECCIÓN 3: Python ahora sabe qué es 'DocumentoSerializer' ---
    documentos = DocumentoSerializer(many=True, read_only=True, source='compra.documentos')

    # --- Campos Calculados (@property) ---
    estado_garantia = serializers.CharField(read_only=True) # Lee la @property del modelo

    class Meta:
        model = Activo
        fields = [
            'uuid', 'numero_serie', 'modelo', # <-- ¡AÑADIDO AQUÍ!
            'tipo_activo', 'marca', 'estado', 
            'usuario_responsable', 'departamento_asignado', 'empresa_interna',
            'fecha_fin_garantia', 'estado_garantia',
            'creado_en', 'actualizado_en',
            'proveedor', 'id_factura', 'fecha_compra', 'rut_compra',
            'especificaciones',
            'documentos'
        ]
# --- FIN DE LA CORRECCIÓN 3 ---