// src/router/index.js

import { createRouter, createWebHistory } from "vue-router";

// --- 1. Importa el Layout ---
import AppLayout from "../components/layout/AppLayout.vue";

// --- 2. Importa tus Vistas ---
import Login from "../views/Login.vue";
import Dashboard from "../views/Dashboard.vue";
import NotFound from "../views/NotFound.vue";
import ActivosLista from "../views/ActivosLista.vue";
import ActivoDetalle from "../views/ActivoDetalle.vue";
import ActivoForm from "../views/ActivoForm.vue";
import CatalogosManager from "../views/CatalogosManager.vue";
import UsuariosManager from "../views/UsuariosManager.vue";
import LogAuditoria from "../views/LogAuditoria.vue";
import UsuarioForm from "../views/UsuarioForm.vue";
import Perfil from "../views/Perfil.vue";
import ForzarCambioPassword from "../views/ForzarCambioPassword.vue";

// --- ¡NO IMPORTES EL STORE AQUÍ! ---
// import { useAuthStore } from '../store/auth.store'; // <-- ESTA LÍNEA SE VA

const routes = [
    // --- Ruta Pública (Sin Layout) ---
    {
        path: "/login",
        name: "Login",
        component: Login,
        meta: { public: true },
    },

    // --- Ruta de Cambio de Contraseña ---
    {
        path: "/forzar-cambio-password",
        name: "ForzarCambioPassword",
        component: ForzarCambioPassword,
        meta: { public: false }, // Sigue siendo privada
    },

    // --- Rutas Privadas (¡Usando el Layout!) ---
    {
        path: "/",
        component: AppLayout,
        meta: { public: false },
        children: [
            // (Aquí van todas tus rutas anidadas: Dashboard, ActivosLista, etc.)
            // ... (el array 'children' que tenías está perfecto) ...
            {
                path: "", 
                name: "Dashboard",
                component: Dashboard,
            },
            {
                path: "activos", 
                name: "ActivosLista",
                component: ActivosLista,
            },
            {
                path: "activos/nuevo",
                name: "ActivoCrear",
                component: ActivoForm,
            },
            {
                path: "activos/:uuid/editar",
                name: "ActivoEditar",
                component: ActivoForm,
                props: true,
            },
            {
                path: "activos/:uuid", 
                name: "ActivoDetalle",
                component: ActivoDetalle,
                props: true,
            },
            {
                path: "catalogos",
                name: "Catalogos",
                component: CatalogosManager,
            },
            {
                path: "usuarios", 
                name: "UsuariosManager",
                component: UsuariosManager,
            },
            {
                path: "usuarios/nuevo",
                name: "UsuarioCrear",
                component: UsuarioForm,
            },
            {
                path: "usuarios/:id/editar",
                name: "UsuarioEditar",
                component: UsuarioForm,
                props: true
            },
            {
                path: "perfil",
                name: "Perfil",
                component: Perfil,
            },
            {
                path: "log",
                name: "Log",
                component: LogAuditoria,
            },
        ],
    },

    // --- Ruta 404 (Siempre al final) ---
    {
        path: "/:pathMatch(.*)*",
        name: "NotFound",
        component: NotFound,
        meta: { public: true },
    },
];

const router = createRouter({
    history: createWebHistory(),
    routes,
});

// --- El "Guardia de Seguridad" (Navigation Guard) ---
router.beforeEach(async (to, from, next) => {
    
    // --- ¡LA MAGIA ESTÁ AQUÍ! ---
    // Importamos el store DINÁMICAMENTE, *dentro* de la función.
    // Esto asegura que Pinia ya se ha inicializado.
    const { useAuthStore } = await import('../store/auth.store');
    const authStore = useAuthStore();

    const token = authStore.token; // Leemos el token desde el estado de Pinia
    const isPublic = to.meta.public;

    if (!isPublic && !token) {
        // No es pública y no hay token -> A Login
        console.log("Acceso denegado. Redirigiendo a Login.");
        next({ name: "Login" });
    } else if (to.name === "Login" && token) {
        // Ya está logueado y trata de ir a Login -> Al Dashboard
        next({ name: "Dashboard" });
    } else {
        // En cualquier otro caso, déjalo pasar
        next();
    }
});
export default router;