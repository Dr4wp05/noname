<template>
  <div>
    <RouterLink to="/activos" class="btn btn-outline-secondary mb-3">
      <i class="bi bi-arrow-left"></i> Volver a la lista
    </RouterLink>

    <div v-if="cargando" class="alert alert-info mt-3">
      Cargando detalle del activo...
    </div>

    <div v-else-if="error" class="alert alert-danger mt-3">
      <strong>Error:</strong> {{ error }}
    </div>

    <div v-else-if="activo" class="mt-3">
      <div class="card content-panel">
        <div class="card-header">
          <h3>
            {{ activo.tipo_activo }} {{ activo.marca }} {{ activo.modelo }}
          </h3>
          <h5 class="text-muted">{{ activo.numero_serie }}</h5>
        </div>

        <div class="card-body">
          <div class="row">
            <div class="col-md-6">
              <h4>Detalles del Activo</h4>
              <ul class="list-group list-group-flush">
                <li class="list-group-item d-flex justify-content-between">
                  <strong>Estado:</strong>
                  <span>{{ activo.estado }}</span>
                </li>
                <li class="list-group-item d-flex justify-content-between">
                  <strong>Garantía:</strong>
                  <span
                    >{{ activo.estado_garantia }} (Vence:
                    {{ activo.fecha_fin_garantia || "N/A" }})</span
                  >
                </li>
                <li class="list-group-item d-flex justify-content-between">
                  <strong>Asignado a:</strong>
                  <span>{{
                    activo.usuario_responsable?.first_name || "Sin asignar"
                  }}</span>
                </li>
                <li class="list-group-item d-flex justify-content-between">
                  <strong>Departamento:</strong>
                  <span>{{ activo.departamento_asignado || "N/A" }}</span>
                </li>
                <li class="list-group-item d-flex justify-content-between">
                  <strong>Empresa Interna:</strong>
                  <span>{{ activo.empresa_interna || "N/A" }}</span>
                </li>
              </ul>
            </div>

            <div class="col-md-6">
              <h4>Origen (Compra)</h4>
              <ul class="list-group list-group-flush">
                <li class="list-group-item d-flex justify-content-between">
                  <strong>Proveedor:</strong>
                  <span>{{ activo.proveedor || "N/A" }}</span>
                </li>
                <li class="list-group-item d-flex justify-content-between">
                  <strong>Fecha Compra:</strong>
                  <span>{{ activo.fecha_compra || "N/A" }}</span>
                </li>
                <li class="list-group-item d-flex justify-content-between">
                  <strong>Factura N°:</strong>
                  <span>{{ activo.id_factura || "N/A" }}</span>
                </li>
              </ul>

              <h4 class="mt-4">Especificaciones</h4>
              <ul
                class="list-group list-group-flush"
                v-if="activo.especificaciones.length > 0"
              >
                <li
                  v-for="spec in activo.especificaciones"
                  :key="spec.componente"
                  class="list-group-item d-flex justify-content-between"
                >
                  <strong>{{ spec.componente }}:</strong>
                  <span>{{ spec.valor }}</span>
                </li>
              </ul>
              <p v-else>No hay especificaciones registradas.</p>
            </div>
          </div>

          <hr />

          <h4>Documentos Asociados</h4>
          <ul v-if="activo.documentos.length > 0" class="list-group">
            <li
              v-for="doc in activo.documentos"
              :key="doc.id"
              class="list-group-item"
            >
              <a :href="doc.archivo" target="_blank">
                <i class="bi bi-file-earmark-pdf"></i> {{ doc.tipo_documento }}
              </a>
            </li>
          </ul>
          <p v-else>No hay documentos registrados.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import { useActivosStore } from '../store/activos.store';
import { storeToRefs } from 'pinia';
// --- 1. ¡NO importes useRoute! ---
import { RouterLink } from 'vue-router'; 

// --- 2. Define las props que el router te pasará ---
const props = defineProps({
  uuid: {
    type: String, // El :uuid de la URL
    required: true,
  },
});

// 3. Inicializar el store
const activosStore = useActivosStore();

// 4. Obtener estado reactivo
const { cargando, error, activoSeleccionado: activo } = storeToRefs(activosStore);

// 5. Cargar los datos
onMounted(() => {
  // 6. ¡Usa el 'uuid' que viene de las props!
  activosStore.fetchActivoDetalle(props.uuid);
});
</script>