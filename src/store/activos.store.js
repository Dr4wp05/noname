// src/store/activos.store.js
import { defineStore } from 'pinia';
import apiClient from '../services/api';

export const useActivosStore = defineStore('activos', {
    state: () => ({
        activos: [],
        loading: false, // Tu variable
        error: null,

        // --- ESTADO QUE FALTABA ---
        activoSeleccionado: null, // Aquí guardaremos el activo que estamos viendo
    }),

    getters: {
        activosCount: (state) => state.activos.length, // Tu getter
    },

    actions: {
        async fetchActivos() {
            this.loading = true;
            this.error = null;
            try {
                const res = await apiClient.get('/activos/');
                this.activos = res.data; // Tu corrección (¡bien!)
            } catch (err) {
                this.error = err;
                console.error('fetchActivos error', err);
            } finally {
                this.loading = false;
            }
        },

        // --- ¡ACCIÓN QUE FALTABA! ---
        async fetchActivoDetalle(uuid) {
            this.loading = true;
            this.error = null;
            this.activoSeleccionado = null; // Limpiamos el activo anterior

            try {
                // Llama al endpoint de detalle (que usa el serializer "pesado")
                const response = await apiClient.get(`/activos/${uuid}/`);

                // Guarda el resultado
                this.activoSeleccionado = response.data;

            } catch (err) {
                console.error('Error al cargar el detalle del activo:', err);
                this.error = 'No se pudo cargar el activo.';
            } finally {
                this.loading = false;
            }
        },

        async crearActivo(datosDelFormulario) {
            this.loading = true;
            this.error = null;

            try {
                // 1. Llamamos al endpoint POST con los datos del formulario
                const response = await apiClient.post('/activos/', datosDelFormulario);

                // 2. Si tiene éxito, añadimos el nuevo activo a nuestra lista
                this.activos.push(response.data);

                // 3. Redirigimos al usuario a la página de detalle del nuevo activo
                router.push({
                    name: 'ActivoDetalle',
                    params: { uuid: response.data.uuid }
                });

            } catch (err) {
                console.error('Error al crear el activo:', err);
                // Aquí guardamos el error para que el formulario lo muestre
                this.error = err.response?.data || 'Error desconocido al crear.';
            } finally {
                this.loading = false;
            }
        },
        async actualizarActivo(uuid, datosDelFormulario) {
            this.loading = true;
            this.error = null;
            try {
                const response = await apiClient.patch(`/activos/${uuid}/`, datosDelFormulario);
                this.activoSeleccionado = response.data;
                this.fetchActivos(); // Refresca la lista

                // ¡YA NO REDIRIGE! Devuelve el activo actualizado
                return response.data;

            } catch (err) {
                console.error('Error al actualizar el activo:', err);
                this.error = err.response?.data || 'Error desconocido al actualizar.';
                return null; // Devuelve null en caso de error
            } finally {
                this.loading = false;
            }
        },
        // --- FIN DE LA ADICIÓN ---

        setActivos(list) {
            this.activos = list;
        },
    },
});