<template>
  <div>
    <h1>Login Page</h1>
    
    <form @submit.prevent="handleLogin">
      <div>
        <label for="email">Email:</label>
        <input type:="email" id="email" v-model="email" required>
      </div>
      <div>
        <label for="password">Password:</label>
        <input type="password" id="password" v-model="password" required>
      </div>
      <button type="submit" :disabled="cargando">
        {{ cargando ? 'Iniciando...' : 'Iniciar Sesión' }}
      </button>
    </form>
    <div v-if="error" style="color: red; margin-top: 10px;">
      {{ error }}
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useAuthStore } from '../store/auth.store';
import { useRouter } from 'vue-router'; // <-- 1. Importamos el Router
import { useCatalogosStore } from '../store/catalogos.store';

// 1. Preparamos las variables
const email = ref('');
const password = ref('');
const cargando = ref(false); // (Opcional: para feedback visual)
const error = ref(null);     // (Opcional: para mostrar errores)

// 2. Obtenemos el store Y el router
const authStore = useAuthStore();
const router = useRouter(); // <-- 2. Obtenemos la instancia del router
const catalogosStore = useCatalogosStore();

// 3. Creamos la función (ahora ASÍNCRONA)
const handleLogin = async () => {
  // Reseteamos el estado
  cargando.value = true;
  error.value = null;

  try {
    // 3. ¡Llamamos a la acción y ESPERAMOS (await) su respuesta!
    const loginExitoso = await authStore.login(email.value, password.value);

    if (loginExitoso) {
      // 4. ¡ÉXITO! Ahora EL COMPONENTE redirige.
      router.push({ name: 'Dashboard' });
      await catalogosStore.fetchCatalogos();
    } else {
      // 5. FRACASO: El store manejó el error, solo mostramos un mensaje.
      error.value = 'Email o contraseña incorrectos.';
    }
  } catch (err) {
    // Error inesperado
    error.value = 'Ocurrió un error. Intente más tarde.';
    console.error(err);
  } finally {
    // Pase lo que pase, dejamos de cargar
    cargando.value = false;
  }
};
</script>