// src/store/auth.store.js
import { defineStore } from 'pinia';
import apiClient from '../services/api';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('authToken') || null,
    usuario: null,
  }),
  getters: {
    isAuthenticated: (state) => !!state.token,
  },
  actions: {
    async login(email, password) {
      try {
        const response = await apiClient.post('/token/', { email, password });
        const token = response.data.access;
        this.token = token;
        localStorage.setItem('authToken', token);
        return true;
      } catch (error) {
        console.error('Error en el login:', error);
        return false;
      }
    },
    logout() {
      this.token = null;
      this.usuario = null;
      localStorage.removeItem('authToken');
    },
  },
});