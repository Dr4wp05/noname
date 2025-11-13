// src/services/api.js

import axios from 'axios';

// Creamos una instancia de Axios con configuración base
const apiClient = axios.create({
    baseURL: 'http://127.0.0.1:8000/api/v1/', // ¡La URL de tu API de Django!
    headers: {
        'Content-Type': 'application/json'
    }
});

// --- ¡Magia! El Interceptor ---
// Esto es un "interceptor". Es una función que se ejecuta
// ANTES de que cada petición sea enviada.
apiClient.interceptors.request.use(
    (config) => {
        // (Usaremos localStorage por ahora, luego lo cambiamos por Pinia)
        const token = localStorage.getItem('authToken');

        if (token) {
            // Si tenemos un token, lo añadimos a la cabecera 'Authorization'
            // Así es como Django sabrá quiénes somos.
            config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

export default apiClient;