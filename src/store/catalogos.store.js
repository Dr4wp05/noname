// src/store/catalogos.store.js

import { defineStore } from 'pinia';
import apiClient from '../services/api';

// Esta es una función "helper" para hacer varias llamadas a la vez.
// No te preocupes mucho por ella, es solo para optimizar.
const fetchAll = (endpoints) => {
    const promises = endpoints.map(endpoint => apiClient.get(endpoint));
    return Promise.all(promises);
};

export const useCatalogosStore = defineStore('catalogos', {
    // --- El Estado (El Caché) ---
    state: () => ({
        // Aquí guardaremos todas las listas que los formularios necesitan
        marcas: [],
        modelos: [],
        tiposActivo: [],
        proveedores: [],
        departamentos: [],
        usuarios: [], // Para el desplegable "Asignar a..."
        estadosActivo: [],
        empresas: [],
        // ...etc.

        // Un simple flag para saber si ya cargamos todo
        catalogosCargados: false,
        error: null,
    }),

    // --- Las Acciones ---
    actions: {
        // Esta es la única acción que necesitamos por ahora.
        async fetchCatalogos() {
            // Si ya los cargamos antes, no hacemos nada.
            if (this.catalogosCargados) return;

            this.error = null;
            console.log('Cargando catálogos desde la API...');

            try {
                // Hacemos todas las llamadas a la API en paralelo
                const [
                    marcasRes,
                    modelosRes,
                    tiposActivoRes,
                    proveedoresRes,
                    departamentosRes,
                    usuariosRes,
                    estadosActivoRes,
                    empresasRes
                ] = await fetchAll([
                    '/marcas/',
                    '/modelos/',
                    '/tipos-activo/',
                    '/proveedores/',
                    '/departamentos/',
                    '/usuarios/',
                    '/estados-activo/',
                    '/empresas/'
                ]);

                // Guardamos cada resultado en su lugar
                this.marcas = marcasRes.data;
                this.modelos = modelosRes.data;
                this.tiposActivo = tiposActivoRes.data;
                this.proveedores = proveedoresRes.data;
                this.departamentos = departamentosRes.data;
                this.usuarios = usuariosRes.data;
                this.estadosActivo = estadosActivoRes.data;
                this.empresas = empresasRes.data;

                // ¡Marcamos el caché como "cargado"!
                this.catalogosCargados = true;
                console.log('Catálogos cargados y cacheados.');

            } catch (err) {
                console.error('Error cargando catálogos:', err);
                this.error = 'No se pudieron cargar los datos maestros.';
                this.catalogosCargados = false; // Permitir reintentar
            }
        }
    }
});