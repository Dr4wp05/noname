<template>
  <div class="app-layout-shell">
    
    <AppSidebar />
    
    <div class="app-main-wrapper">
      
      <AppHeader />
      
      <main class="app-main-content">
        <div class="content-panel">
          <RouterView />
        </div>
      </main>
      
    </div>
  </div>
</template>

<script setup>
import AppSidebar from './AppSidebar.vue';
import AppHeader from './AppHeader.vue';
// RouterView se importa automáticamente
</script>