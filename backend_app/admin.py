# Inacap-SGIT/inventario/admin.py

from django.contrib import admin
from .models import (
    Usuario, Rol, Departamento, Empresa, TipoActivo, 
    Marca, Proveedor, EstadoActivo, Componente, TipoDocumento,
    Compra, Activo, ActivoEspecificacion, Documento, LogAuditoria, Modelo
)

# --- Registros Simples (Tus Catálogos) ---
# Esto te permitirá crear tus "etiquetas" desde el admin
admin.site.register(Rol)
admin.site.register(Departamento)
admin.site.register(Empresa)
admin.site.register(TipoActivo)
admin.site.register(Marca)
admin.site.register(Proveedor)
admin.site.register(EstadoActivo)
admin.site.register(Componente)
admin.site.register(TipoDocumento)

# --- Registros Personalizados (Para mejor visualización) ---

class DocumentoInline(admin.TabularInline):
    # Permite añadir Documentos (PDFs) directamente al crear una Compra
    model = Documento
    extra = 1 # Muestra 1 campo de subida vacío

class CompraAdmin(admin.ModelAdmin):
    # Personaliza cómo se ve la Compra en el admin
    list_display = ('id_factura', 'proveedor', 'fecha_compra', 'creado_por')
    list_filter = ('proveedor', 'fecha_compra')
    search_fields = ('id_factura', 'proveedor__nombre')
    inlines = [DocumentoInline] # ¡Añade el Inline de Documento aquí!

class ActivoEspecificacionInline(admin.TabularInline):
    # Permite añadir Especificaciones (CPU, RAM) al crear un Activo
    model = ActivoEspecificacion
    extra = 2 # Muestra 2 campos de especificaciones vacíos

class ActivoAdmin(admin.ModelAdmin):
    # Personaliza cómo se ve el Activo en el admin
    list_display = ('uuid', 'numero_serie', 'tipo_activo', 'marca', 'estado', 'usuario_responsable', 'estado_garantia')
    list_filter = ('estado', 'tipo_activo', 'marca', 'departamento_asignado')
    search_fields = ('numero_serie', 'modelo', 'uuid', 'usuario_responsable__email')
    readonly_fields = ('estado_garantia',) # Muestra la propiedad calculada
    inlines = [ActivoEspecificacionInline] # ¡Añade el Inline de Especificaciones!

# --- AÑADE ESTO ---
@admin.register(Modelo)
class ModeloAdmin(admin.ModelAdmin):
    # Esto te permite filtrar y buscar modelos fácilmente
    list_display = ('nombre', 'marca')
    list_filter = ('marca',)
    search_fields = ('nombre', 'marca__nombre')
# --- FIN DE LA ADICIÓN --- 

# --- Registros Finales ---
admin.site.register(Compra, CompraAdmin)
admin.site.register(Activo, ActivoAdmin)
admin.site.register(Usuario) # Registra tu modelo de Usuario personalizado
admin.site.register(LogAuditoria) # Para ver el log