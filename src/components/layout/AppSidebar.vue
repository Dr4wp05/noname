<template>
  <aside class="app-sidebar">
    <nav>
      <ul>
        <li>
          <RouterLink to="/">
            <i class="bi bi-grid-fill"></i> <span>Dashboard</span>
          </RouterLink>
        </li>
        
        <li>
          <RouterLink to="/activos">
            <i class="bi bi-hdd-stack-fill"></i>
            <span>Activos</span>
          </RouterLink>
        </li>

        <li>
          <RouterLink to="/catalogos">
            <i class="bi bi-tags-fill"></i>
            <span>Catálogos (Etiquetas)</span>
          </RouterLink>
        </li>

        <li>
          <RouterLink to="/usuarios">
            <i class="bi bi-people-fill"></i>
            <span>Usuarios</span>
          </RouterLink>
        </li>

        <li>
          <RouterLink to="/log">
            <i class="bi bi-clipboard2-data-fill"></i>
            <span>Auditoría (Log)</span>
          </RouterLink>
        </li>

      </ul>
    </nav>
  </aside>
</template>

<script setup>
import { RouterLink } from 'vue-router';
</script>