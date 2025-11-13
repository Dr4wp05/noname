<template>
  <div>
    <h1 class="mb-4">{{ isEditing ? 'Editar Activo' : 'Crear Nuevo Activo' }}</h1>
    
    <div v-if="isEditing && activosStore.loading" class="alert alert-info">
      Cargando datos del activo...
    </div>
    
    <form v-else @submit.prevent="handleSubmit" class="card content-panel p-4">
      
      <div class="row mb-3">
        <div class="col-md-4">
          <label for="tipoActivo" class="form-label">Tipo de Activo</label>
          <select id="tipoActivo" v-model="activoForm.tipo_activo" class="form-select" required>
            <option disabled value="">Seleccione un tipo...</option>
            <option v-for="tipo in tiposActivo" :key="tipo.id" :value="tipo.id">
              {{ tipo.nombre }}
            </option>
          </select>
        </div>
        
        <div class="col-md-4">
          <label for="marca" class="form-label">Marca</label>
          <select id="marca" v-model="activoForm.marca" class="form-select" required>
            <option disabled value="">Seleccione una marca...</option>
            <option v-for="marca in marcas" :key="marca.id" :value="marca.id">
              {{ marca.nombre }}
            </option>
          </select>
        </div>

        <div class="col-md-4">
          <label for="modelo" class="form-label">Modelo</label>
          <select id="modelo" v-model="activoForm.modelo" class="form-select" required>
            <option disabled value="">Seleccione un modelo...</option>
            <option v-for="modelo in modelosFiltrados" :key="modelo.id" :value="modelo.id">
              {{ modelo.nombre }}
            </option>
          </select>
        </div>
      </div>

      <div class="row mb-3">
        <div class="col-md-6">
          <label for="numeroSerie" class="form-label">Número de Serie</label>
          <input type="text" id="numeroSerie" v-model="activoForm.numero_serie" class="form-control" required>
        </div>
        <div class="col-md-6">
          <label for="estado" class="form-label">Estado</label>
          <select id="estado" v-model="activoForm.estado" class="form-select" required>
            <option disabled value="">Seleccione un estado...</option>
            <option v-for="est in estadosActivo" :key="est.id" :value="est.id">
              {{ est.nombre }}
            </option>
          </select>
        </div>
      </div>
      
      <div class="row mb-3">
        <div class="col-md-6">
          <label for="departamento" class="form-label">Departamento (Asignado)</label>
          <select id="departamento" v-model="activoForm.departamento_asignado" class="form-select">
            <option :value="null">(Opcional)</option>
            <option v-for="depto in departamentos" :key="depto.id" :value="depto.id">
              {{ depto.nombre }}
            </option>
          </select>
        </div>
        <div class="col-md-6">
          <label for="usuario" class="form-label">Usuario (Responsable)</label>
          <select id="usuario" v-model="activoForm.usuario_responsable" class="form-select">
            <option :value="null">(Opcional)</option>
            <option v-for="usr in usuarios" :key="usr.id" :value="usr.id">
              {{ usr.first_name }} {{ usr.last_name }}
            </option>
          </select>
        </div>
      </div>
      
      <hr>
      
      <div class="d-flex justify-content-end">
        <RouterLink to="/activos" class="btn btn-secondary me-2">
          Cancelar
        </RouterLink>
        <button type="submit" class="btn btn-primary" :disabled="activosStore.loading">
          {{ isEditing ? 'Actualizar Activo' : 'Guardar Activo' }}
        </button>
      </div>

      <div v-if="activosStore.error" class="alert alert-danger mt-3">
        <strong>Error:</strong> No se pudo guardar el activo.
        <pre>{{ activosStore.error }}</pre>
      </div>

    </form>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { RouterLink, useRoute, useRouter } from 'vue-router';import { useCatalogosStore } from '../store/catalogos.store';
import { useActivosStore } from '../store/activos.store';
import { storeToRefs } from 'pinia';

// --- 1. Definir Props ---
const props = defineProps({
  uuid: {
    type: String,
    required: false
  }
});

// --- 2. Inicializar Stores ---
const catalogosStore = useCatalogosStore();
const activosStore = useActivosStore();

// --- 3. Obtener Catálogos del "Caché" ---
const { 
  marcas, 
  modelos, 
  tiposActivo, 
  departamentos, 
  usuarios, 
  estadosActivo 
} = storeToRefs(catalogosStore);

// --- 4. Obtener Estado de Activos ---
const { activoSeleccionado } = storeToRefs(activosStore);

// --- 5. Definir el Objeto del Formulario ---
// (Este objeto se rellena con IDs)
const activoForm = ref({
  tipo_activo: '',
  marca: '',
  modelo: '',
  numero_serie: '',
  estado: '',
  departamento_asignado: null,
  usuario_responsable: null,
});

// --- 6. Lógica de "Modo" ---
const isEditing = computed(() => !!props.uuid);

// --- 7. Lógica de Modelos Filtrados ---
const modelosFiltrados = computed(() => {
  if (!activoForm.value.marca) return []; 
  // Filtra la lista de modelos por el ID de la marca seleccionada
  return modelos.value.filter(
    (modelo) => modelo.marca === activoForm.value.marca
  );
});

// --- 8. Lógica de Carga (onMounted) ---
onMounted(async () => {
  // ¡ESPERAMOS (await) a que los catálogos carguen PRIMERO!
  // Esto arregla la "race condition".
  await catalogosStore.fetchCatalogos();
  
  if (isEditing.value) {
    // Si editamos, buscamos el activo (y esperamos)
    await activosStore.fetchActivoDetalle(props.uuid);
  } else {
    // Si creamos, reseteamos el formulario
    activoForm.value = {
      tipo_activo: '', marca: '', modelo: '', numero_serie: '', estado: '',
      departamento_asignado: null, usuario_responsable: null,
    };
  }
});

// --- 9. "Watcher" para rellenar el formulario (¡CORREGIDO!) ---
// Ahora que 'activoSeleccionado' tiene objetos, es mucho más fácil.
watch(activoSeleccionado, (activo) => {
  if (activo && isEditing.value) {
    
    // Mapeamos los IDs directamente. No más '.find()' frágiles.
    activoForm.value = {
      tipo_activo: activo.tipo_activo?.id || '',
      marca: activo.marca?.id || '',
      modelo: activo.modelo?.id || '',
      numero_serie: activo.numero_serie,
      estado: activo.estado?.id || '',
      departamento_asignado: activo.departamento_asignado?.id || null,
      usuario_responsable: activo.usuario_responsable?.id || null,
    };
  }
});

// --- 10. Lógica de Envío (Sin cambios) ---
const handleSubmit = () => {
  if (isEditing.value) {
    console.log("Datos a actualizar:", activoForm.value);
    activosStore.actualizarActivo(props.uuid, activoForm.value);
  } else {
    console.log("Datos a crear:", activoForm.value);
    activosStore.crearActivo(activoForm.value);
  }
};
</script>