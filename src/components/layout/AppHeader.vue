<template>
  <header class="app-header">
    <h2>Sistema de Gestión de Inventario</h2>
    <div class="header-user-menu">
      <span>{{ authStore.usuario?.email || "Usuario" }}</span>
      <button @click="authStore.logout()" class="btn-logout">
        <i class="bi bi-box-arrow-right"></i>
      </button>
    </div>
  </header>
</template>

<script setup>
import { useAuthStore } from "../../store/auth.store";
const authStore = useAuthStore();
</script>
