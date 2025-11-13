<template>
    <div>
        <h1 class="mb-4">Gestión de Activos</h1>

        <div v-if="cargando" class="alert alert-info">
            <i class="bi bi-arrow-clockwise"></i> Cargando activos...
        </div>

        <div v-else-if="error" class="alert alert-danger">
            <strong>Error:</strong> {{ error }}
        </div>

        <BTableSimple v-else-if="activos.length > 0" responsive striped hover>
            <BThead>
                <BTr>
                    <BTh>Tipo de Activo</BTh>
                    <BTh>Marca</BTh>
                    <BTh>Modelo</BTh>
                    <BTh>N° de Serie</BTh>
                    <BTh>Estado</BTh>
                    <BTh>Acciones</BTh>
                </BTr>
            </BThead>
            <BTbody>
                <BTr v-for="activo in activos" :key="activo.uuid">
                    <BTd>{{ activo.tipo_activo }}</BTd>
                    <BTd>{{ activo.marca }}</BTd>
                    <BTd>Modelo (Pronto)</BTd>
                    <BTd>{{ activo.numero_serie }}</BTd>
                    <BTd>{{ activo.estado }}</BTd>
                    <BTd>
                        <RouterLink :to="{ name: 'ActivoDetalle', params: { uuid: activo.uuid } }"
                            class="btn btn-sm btn-primary">
                            <i class="bi bi-eye-fill"></i> Ver
                        </RouterLink>
                        <RouterLink :to="{ name: 'ActivoEditar', params: { uuid: activo.uuid } }"
                            class="btn btn-sm btn-warning ms-2">
                            <i class="bi bi-pencil-fill"></i> Editar
                        </RouterLink>
                    </BTd>
                </BTr>
            </BTbody>
        </BTableSimple>

        <div v-else class="alert alert-secondary">
            No se encontraron activos en la base de datos.
        </div>

    </div>
</template>

<script setup>
// --- 1. Importaciones ---
import { onMounted } from 'vue';
import { storeToRefs } from 'pinia'; // Para mantener la reactividad
import { useActivosStore } from '../store/activos.store'; // Nuestro cerebro de activos
import { RouterLink } from 'vue-router'; // Para los enlaces de detalle
import {
    BTableSimple, BThead, BTbody, BTr, BTh, BTd
} from 'bootstrap-vue-next'; // Componentes de tabla

// --- 2. Inicialización del Store ---
const activosStore = useActivosStore();

// --- 3. Obtener Estado Reactivo ---
// Desempaquetamos el state del store usando storeToRefs
// para que 'activos', 'cargando' y 'error' sean reactivos.
const { activos, cargando, error } = storeToRefs(activosStore);

// --- 4. Cargar los Datos ---
// onMounted se ejecuta en cuanto el componente se "dibuja".
onMounted(() => {
    // Le decimos al store que vaya a buscar los activos a la API.
    activosStore.fetchActivos();
});
</script>