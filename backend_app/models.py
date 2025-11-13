# --- SECCIÓN 1: IMPORTACIONES DE MÓDULOS ---

import uuid  # Importa la biblioteca 'uuid' para generar identificadores únicos universales (UUIDs).
from django.db import models  # Importa el módulo de modelos de Django, el núcleo del ORM (Object-Relational Mapper).
from django.contrib.auth.models import (
    AbstractUser, BaseUserManager
)  # Importa clases base para construir un modelo de usuario personalizado.
from django.utils.translation import gettext_lazy as _  # Importa la utilidad de internacionalización (i18n) para marcar texto traducible.
from django.conf import settings  # Importa el objeto 'settings' de Django para referenciar el modelo de usuario activo (AUTH_USER_MODEL).
from django.utils import timezone  # Importa las utilidades de manejo de fechas y horas de Django.

# --- SECCIÓN 2: DOMINIO DE GOBERNANZA (USUARIOS, ROLES Y DEPARTAMENTOS) ---
# Define la arquitectura de Control de Acceso Basado en Roles (RBAC) y la estructura organizacional.

class Departamento(models.Model):
    # Define el modelo 'Departamento', que se traduce en la tabla 'inventario_departamento'.
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Departamento")
    # Define un campo de texto (VARCHAR) con una restricción de unicidad (UNIQUE) a nivel de base de datos.

    class Meta:
        # Define una clase interna para configurar los metadatos del modelo 'Departamento'.
        verbose_name = "Departamento"
        # Asigna el nombre singular 'Departamento' para ser usado en la interfaz de administración (admin).
        verbose_name_plural = "Departamentos"
        # Asigna el nombre plural 'Departamentos' para ser usado en el admin.
        ordering = ['nombre']
        # Especifica el ordenamiento por defecto (ORDER BY nombre) al consultar 'Departamento'.

    def __str__(self):
        # Define el método de representación en string, invocado cuando se imprime una instancia.
        return self.nombre
        # Retorna el valor del atributo 'nombre' como la representación textual del objeto.

class Rol(models.Model):
    # Define el modelo 'Rol', implementando la arquitectura de 3 niveles de privilegio (Nivel 1, 2, 3).
    NIVEL_LECTOR = 1
    # Define una constante de clase para el Nivel 1 (Lector).
    NIVEL_GESTOR = 2
    # Define una constante de clase para el Nivel 2 (Gestor).
    NIVEL_ADMINISTRADOR = 3
    # Define una constante de clase para el Nivel 3 (Administrador).
    NIVELES_CHOICES = [
        (NIVEL_LECTOR, 'Lector'),
        (NIVEL_GESTOR, 'Gestor'),
        (NIVEL_ADMINISTRADOR, 'Administrador'),
    ]
    # Define una tupla de opciones (choices) para el campo 'nivel', usada en formularios y el admin.
    nombre = models.CharField(max_length=50, unique=True, verbose_name="Nombre del Rol")
    # Define el nombre legible del rol (ej. "Lector"), con restricción de unicidad.
    nivel = models.PositiveSmallIntegerField(choices=NIVELES_CHOICES, unique=True, verbose_name="Nivel de Privilegio")
    # Define un campo de entero pequeño (SMALLINT) que almacena el nivel (1, 2 o 3). Es único.

    class Meta:
        # Define los metadatos del modelo 'Rol'.
        verbose_name = "Rol de Usuario"
        # Asigna el nombre singular para el admin.
        verbose_name_plural = "Roles de Usuario"
        # Asigna el nombre plural para el admin.
        ordering = ['nivel']
        # Ordena los roles por su nivel (1, 2, 3) por defecto.

    def __str__(self):
        # Define el método de representación en string.
        return self.get_nivel_display()
        # Retorna la representación legible del 'nivel' (ej. "Lector") en lugar del entero (ej. 1).

class CustomUsuarioManager(BaseUserManager):
    # Define un 'Manager' personalizado para el modelo 'Usuario', requerido al usar 'AbstractUser'.
    def create_user(self, email, password, **extra_fields):
        # Define el método para crear un usuario estándar (no superusuario).
        if not email:
            # Valida la presencia del email.
            raise ValueError(_('El Email es obligatorio'))
            # Lanza un error si el email está ausente.
        email = self.normalize_email(email)
        # Normaliza el email (ej. convirtiendo el dominio a minúsculas).
        user = self.model(email=email, **extra_fields)
        # Instancia el modelo 'Usuario' con el email y campos adicionales.
        user.set_password(password)
        # Hashea (cifra) la contraseña usando el método de seguridad de Django.
        user.save(using=self._db)
        # Guarda la instancia del usuario en la base de datos.
        return user
        # Retorna el objeto 'user' creado.

    def create_superuser(self, email, password, **extra_fields):
        # Define el método para crear un superusuario (ej. vía 'createsuperuser').
        extra_fields.setdefault('is_staff', True)
        # Asigna 'is_staff' (acceso al admin) como verdadero por defecto.
        extra_fields.setdefault('is_superuser', True)
        # Asigna 'is_superuser' (permisos totales) como verdadero por defecto.

        if extra_fields.get('is_staff') is not True:
            # Valida que 'is_staff' sea verdadero.
            raise ValueError(_('Superuser debe tener is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            # Valida que 'is_superuser' sea verdadero.
            raise ValueError(_('Superuser debe tener is_superuser=True.'))

        try:
            # Intenta obtener el Rol de Administrador (Nivel 3).
            admin_rol = Rol.objects.get(nivel=Rol.NIVEL_ADMINISTRADOR)
        except Rol.DoesNotExist:
            # Si la base de datos está vacía (ej. primera migración).
            admin_rol = Rol.objects.create(nivel=Rol.NIVEL_ADMINISTRADOR, nombre="Administrador")
            # Crea el rol de Administrador automáticamente.
        
        extra_fields['rol'] = admin_rol
        # Asigna el 'Rol' de Administrador (Nivel 3) a la cuenta del superusuario.
        return self.create_user(email, password, **extra_fields)
        # Llama al método 'create_user' para finalizar la creación.

class Usuario(AbstractUser):
    # Define el modelo 'Usuario' unificado, heredando de 'AbstractUser'.
    # Este modelo representa tanto a usuarios con login como a empleados asignables.
    username = None
    # Deshabilita el campo 'username' estándar de Django.
    email = models.EmailField(_('email address'), unique=True)
    # Define 'email' como el campo de login, con restricción de unicidad.

    rut = models.CharField(max_length=12, unique=True, verbose_name="RUT")
    # Campo personalizado para el RUT, con restricción de unicidad.
    rol = models.ForeignKey(
        Rol, 
        on_delete=models.PROTECT, 
        # Establece una relación uno-a-muchos con 'Rol'.
        # 'on_delete=PROTECT' impide borrar un Rol si tiene usuarios asignados.
        verbose_name="Rol en el Sistema", 
        null=True, blank=True, 
        # 'null=True' permite que un empleado exista sin rol (sin login).
        help_text="Define los permisos. Nulo si es un empleado sin acceso."
    )
    departamento = models.ForeignKey(
        Departamento, 
        on_delete=models.SET_NULL, 
        # Establece una relación uno-a-muchos con 'Departamento'.
        # 'on_delete=SET_NULL' asigna NULL si el departamento es eliminado.
        null=True, blank=True, 
        verbose_name="Departamento"
    )
    forzar_cambio_pass = models.BooleanField(
        default=False, 
        # Campo booleano (BOOLEAN) para el requisito de forzar cambio de contraseña.
        verbose_name="Forzar cambio de contraseña",
        help_text="Obliga a cambiar la contraseña en el primer login."
    )
    
    USERNAME_FIELD = 'email'
    # Especifica a Django que 'email' es el campo de autenticación.
    REQUIRED_FIELDS = ['first_name', 'last_name', 'rut']
    # Campos requeridos al ejecutar 'createsuperuser'.

    objects = CustomUsuarioManager()
    # Asigna el 'Manager' personalizado al modelo.

    class Meta:
        # Define los metadatos del modelo 'Usuario'.
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def __str__(self):
        # Define el método de representación en string.
        return self.get_full_name() or self.email
        # Retorna el nombre completo (ej. "Matias Ortiz") o el email.

# --- SECCIÓN 3: DOMINIO DE CATÁLOGOS (DATOS MAESTROS) ---
# Clases que implementan el "CRUD de etiquetas". Normalizan (3FN) los datos.

class TipoActivo(models.Model):
    # Define el modelo 'TipoActivo' (ej. Laptop, Servidor).
    nombre = models.CharField(max_length=100, unique=True)
    # Campo de texto único (VARCHAR) para el nombre del tipo.
    class Meta:
        verbose_name = "Tipo de Activo"
        verbose_name_plural = "Tipos de Activo"
        ordering = ['nombre']
    def __str__(self):
        return self.nombre

class Marca(models.Model):
    # Define el modelo 'Marca' (ej. HP, Lenovo).
    nombre = models.CharField(max_length=100, unique=True)
    # Campo de texto único (VARCHAR) para el nombre de la marca.
    class Meta:
        verbose_name = "Marca"
        verbose_name_plural = "Marcas"
        ordering = ['nombre']
    def __str__(self):
        return self.nombre

class Modelo(models.Model):
    """
    Catálogo de Modelos (ej. "ThinkPad X1", "Latitude 5490").
    Esto resuelve el problema de "modelo" vs "Modelo".
    """
    # Un modelo SIEMPRE pertenece a una marca
    marca = models.ForeignKey(Marca, on_delete=models.CASCADE, verbose_name="Marca")
    nombre = models.CharField(max_length=150, verbose_name="Nombre del Modelo")

    class Meta:
        verbose_name = "Modelo de Activo"
        verbose_name_plural = "Modelos de Activo"
        ordering = ['marca', 'nombre']
        # Nos aseguramos que no puedas registrar "ThinkPad X1" dos veces para "Lenovo"
        unique_together = ('marca', 'nombre') 

    def __str__(self):
        # Muestra "Lenovo - ThinkPad X1"
        return f"{self.marca.nombre} - {self.nombre}"

class Proveedor(models.Model):
    # Define el modelo 'Proveedor' (la empresa que vende).
    nombre = models.CharField(max_length=200, unique=True, verbose_name="Nombre Proveedor")
    # Nombre del proveedor.
    rut = models.CharField(max_length=12, unique=True, verbose_name="RUT Proveedor")
    # RUT del proveedor.
    email_contacto = models.EmailField(blank=True, null=True)
    # Email de contacto (opcional).
    telefono_contacto = models.CharField(max_length=20, blank=True, null=True)
    # Teléfono de contacto (opcional).
    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"
        ordering = ['nombre']
    def __str__(self):
        return f"{self.nombre} ({self.rut})"

class EstadoActivo(models.Model):
    # Define el modelo 'EstadoActivo' (ej. En Uso, Disponible).
    nombre = models.CharField(max_length=50, unique=True)
    # Nombre del estado (ej. "En Mantenimiento").
    class Meta:
        verbose_name = "Estado de Activo"
        verbose_name_plural = "Estados de Activo"
    def __str__(self):
        return self.nombre

class Componente(models.Model):
    # Define el modelo 'Componente' (ej. CPU, RAM, GPU).
    nombre = models.CharField(max_length=100, unique=True)
    # Nombre del componente (ej. "Almacenamiento").
    class Meta:
        verbose_name = "Componente"
        verbose_name_plural = "Componentes"
        ordering = ['nombre']
    def __str__(self):
        return self.nombre

class Empresa(models.Model):
    # Define el modelo 'Empresa' (las 33 empresas internas del grupo).
    nombre = models.CharField(max_length=150, unique=True)
    # Nombre de la empresa interna.
    rut = models.CharField(max_length=12, unique=True)
    # RUT de la empresa interna.
    class Meta:
        verbose_name = _('Empresa (Interna)')
        verbose_name_plural = _('Empresas (Internas)')
        ordering = ['nombre']
    def __str__(self):
        return f"{self.nombre} ({self.rut})"

class TipoDocumento(models.Model):
    # Define el modelo 'TipoDocumento' (ej. Factura, Boleta).
    nombre = models.CharField(max_length=50, unique=True)
    # Nombre del tipo de documento.
    class Meta:
        verbose_name = _('Tipo de Documento')
        verbose_name_plural = _('Tipos de Documento')
    def __str__(self):
        return self.nombre

# --- SECCIÓN 4: DOMINIO OPERATIVO (TRANSACCIONES) ---
# Clases centrales que gestionan las compras y los activos.

class Compra(models.Model):
    # Define el modelo 'Compra', que agrupa activos bajo una factura.
    id_factura = models.CharField(max_length=100, unique=True, db_index=True, verbose_name="ID de Factura/Compra")
    # ID de la factura (ej. N° 77458), indexado (db_index=True) para búsquedas rápidas.
    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, verbose_name="Proveedor")
    # Relación uno-a-muchos con 'Proveedor'.
    rut_compra = models.CharField(max_length=12, verbose_name="RUT usado en la compra")
    # Almacena el RUT específico usado en esa transacción.
    fecha_compra = models.DateField(verbose_name="Fecha de Compra")
    # Campo de fecha (DATE) para la compra.
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    # Relación FK al 'Usuario' que registró la compra.
    creado_en = models.DateTimeField(auto_now_add=True)
    # Sello de tiempo (TIMESTAMP) automático en la creación.

    class Meta:
        verbose_name = "Compra / Factura"
        verbose_name_plural = "Compras / Facturas"
        ordering = ['-fecha_compra']
        # Ordena las compras de la más reciente a la más antigua.

    def __str__(self):
        return f"Factura {self.id_factura} ({self.proveedor.nombre})"

class Activo(models.Model):
    # Define el modelo 'Activo', la entidad central del inventario.
    # La PK (id) es un 'SERIAL' (entero) por defecto, para eficiencia en JOINs.
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, unique=True, db_index=True,
        # Campo 'UUID' secundario, indexado, para uso en URLs y QRs (seguridad).
        help_text="ID público para URLs y QR. No es la Primary Key."
    )
    numero_serie = models.CharField(max_length=255, unique=True, db_index=True, verbose_name="Número de Serie")
    # Identificador único del hardware, indexado para búsquedas.
    modelo = models.ForeignKey(Modelo, on_delete=models.PROTECT, verbose_name="Modelo", null=True, blank=True)    # Modelo del activo (ej. "ThinkPad X1 Carbon").
    # --- Relaciones de Catálogo ---
    tipo_activo = models.ForeignKey(TipoActivo, on_delete=models.PROTECT, verbose_name="Tipo de Activo")
    # FK a 'TipoActivo'.
    marca = models.ForeignKey(Marca, on_delete=models.PROTECT, verbose_name="Marca")
    # FK a 'Marca'.
    estado = models.ForeignKey(EstadoActivo, on_delete=models.PROTECT, verbose_name="Estado")
    # FK a 'EstadoActivo'.

    # --- Relación de Origen (3FN) ---
    compra = models.ForeignKey(
        Compra, 
        on_delete=models.PROTECT, 
        verbose_name="Compra Asociada",
        related_name="activos",
        # 'related_name' permite 'compra.activos.all()' para obtener los activos.
        null=True, blank=True
    )

    # --- Relación de Asignación (Soluciona "Matias Ortiz") ---
    usuario_responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL, # FK al modelo 'Usuario' unificado.
        on_delete=models.SET_NULL, 
        verbose_name="Usuario Responsable",
        related_name="activos_asignados",
        null=True, blank=True
    )
    departamento_asignado = models.ForeignKey(
        Departamento, 
        on_delete=models.SET_NULL,
        verbose_name="Departamento Asignado",
        null=True, blank=True
    )
    empresa_interna = models.ForeignKey(
        Empresa,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name="Empresa Interna (Asignada)"
    )
    
    # --- Información de Garantía (Fuente de Verdad Única) ---
    fecha_fin_garantia = models.DateField(
        verbose_name="Fecha Fin de Garantía", 
        null=True, blank=True,
        help_text="Dejar en blanco si no aplica."
    )
    
    creado_en = models.DateTimeField(auto_now_add=True)
    # Sello de tiempo (TIMESTAMP) automático en la creación.
    actualizado_en = models.DateTimeField(auto_now=True)
    # Sello de tiempo (TIMESTAMP) automático en cada actualización.

    class Meta:
        verbose_name = "Activo"
        verbose_name_plural = "Activos"
        ordering = ['-creado_en']

    def __str__(self):
        return f"{self.tipo_activo.nombre} {self.marca.nombre} (S/N: {self.numero_serie})"

    @property
    # Define un método de solo lectura que se comporta como un atributo.
    def estado_garantia(self):
        # Propiedad calculada que reemplaza la tabla 'GarantiaEstado'.
        # Esto asegura que el estado siempre refleje la fecha (integridad).
        if not self.fecha_fin_garantia:
            # Si no hay fecha definida.
            return "Sin Garantía"
        if self.fecha_fin_garantia < timezone.now().date():
            # Si la fecha de garantía es anterior a hoy.
            return "Vencida"
        return "Vigente"
        # Si la fecha es hoy o futura.

class Documento(models.Model):
    # Define el modelo 'Documento' (el archivo PDF).
    compra = models.ForeignKey(
        Compra, 
        on_delete=models.CASCADE, 
        # 'on_delete=CASCADE' borra los documentos si se borra la 'Compra'.
        related_name="documentos", 
        verbose_name="Compra"
    )
    tipo_documento = models.ForeignKey(
        TipoDocumento,
        on_delete=models.PROTECT,
        # FK al catálogo 'TipoDocumento'.
        verbose_name=_("Tipo de Documento")
    )
    archivo = models.FileField(upload_to='documentos/%Y/%m/', verbose_name="Archivo PDF")
    # Campo de archivo. 'upload_to' define la ruta de almacenamiento (ej. S3).
    subido_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True,
        verbose_name="Subido por"
    )
    fecha_subida = models.DateTimeField(auto_now_add=True)
    # Sello de tiempo de la subida.
    validado = models.BooleanField(default=False, verbose_name="Documento Validado")
    # Campo booleano para el futuro proceso de validación/OCR.
    checksum = models.CharField(
        max_length=64, blank=True, null=True, editable=False,
        # Campo para almacenar el hash (SHA256) del archivo para verificar integridad.
        help_text="Checksum SHA256 para verificar integridad del archivo."
    )
    metadata_ocr = models.JSONField(
        blank=True, null=True, editable=False,
        # Campo JSONB de PostgreSQL para guardar los datos extraídos por el OCR.
        help_text="Datos extraídos por OCR (futuro)."
    )

    class Meta:
        verbose_name = "Documento"
        verbose_name_plural = "Documentos"

    def __str__(self):
        return f"{self.tipo_documento.nombre} de {self.compra.id_factura}"

# --- SECCIÓN 5: DOMINIO DE ESPECIFICACIONES (MODELO FLEXIBLE) ---

class ActivoEspecificacion(models.Model):
    # Define el modelo para las especificaciones (ej. Activo 5 -> CPU -> "Intel i5").
    activo = models.ForeignKey(
        Activo, 
        on_delete=models.CASCADE, 
        # Si se borra el 'Activo', se borran sus especificaciones.
        related_name="especificaciones", 
        verbose_name="Activo"
    )
    componente = models.ForeignKey(
        Componente, 
        on_delete=models.PROTECT, 
        related_name="valores", 
        verbose_name="Componente"
    )
    valor = models.CharField(max_length=255, verbose_name="Valor")
    # Campo de texto (VARCHAR) simple para el valor (ej. "16GB DDR5").
    # Se simplifica para evitar la complejidad de `valor_catalogo` vs `valor_libre`.

    class Meta:
        verbose_name = "Especificación de Activo"
        verbose_name_plural = "Especificaciones de Activo"
        unique_together = ('activo', 'componente') 
        # Restricción de base de datos (UNIQUE) que impide asignar dos 'CPU' al mismo 'Activo'.

    def __str__(self):
        return f"{self.activo}: {self.componente.nombre} = {self.valor}"

# --- SECCIÓN 6: DOMINIO DE AUDITORÍA ---

class LogAuditoria(models.Model):
    # Define el modelo 'LogAuditoria', que registra todos los cambios.
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        # 'SET_NULL' preserva el log aunque el usuario sea borrado.
        null=True, blank=True,
        verbose_name="Usuario"
    )
    fecha_hora = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora")
    # Sello de tiempo automático (TIMESTAMP) en la creación.
    accion = models.CharField(max_length=100, verbose_name="Acción Realizada")
    # Texto que describe la acción (ej. "ACTUALIZAR_ACTIVO").
    entidad_afectada = models.CharField(max_length=50, null=True, blank=True)
    # El tipo de modelo afectado (ej. "Activo").
    entidad_id = models.IntegerField(null=True, blank=True)
    # El ID (PK) del objeto afectado (ej. 5).
    detalles_json = models.JSONField(
        null=True, blank=True, 
        verbose_name="Detalles (JSON)",
        # Campo JSONB de PostgreSQL para guardar el "antes" y "después".
        help_text="Almacena cambios, ej: {'estado': ['Disponible', 'En Uso']}"
    )

    class Meta:
        verbose_name = "Log de Auditoría"
        verbose_name_plural = "Logs de Auditoría"
        ordering = ['-fecha_hora']
        # Ordena los logs del más reciente al más antiguo por defecto.

    def __str__(self):
        user_email = self.usuario.email if self.usuario else "Sistema"
        # Obtiene el email del usuario o "Sistema" si la acción fue automática.
        return f"[{self.fecha_hora.strftime('%Y-%m-%d %H:%M')}] {user_email} - {self.accion}"
        # Retorna una representación legible para el log.