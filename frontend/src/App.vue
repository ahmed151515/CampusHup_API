<script setup lang="ts">
import { onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from './stores/auth'
import MainLayout from './components/MainLayout.vue'
import ToastContainer from './components/common/ToastContainer.vue'

const route = useRoute()
const authStore = useAuthStore()

onMounted(() => {
  authStore.checkSession()
})
</script>

<template>
  <ToastContainer />
  <!-- Use MainLayout for authenticated routes, otherwise just show router-view (e.g. Login page) -->
  <MainLayout v-if="authStore.isAuthenticated && route.meta.requiresAuth !== false" />
  <router-view v-else />
</template>
