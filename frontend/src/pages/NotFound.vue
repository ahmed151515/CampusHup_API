<template>
  <div class="error-container">
    <h1 class="error-code">404</h1>
    <h2 class="error-title">Page Not Found</h2>
    <p class="error-msg">The page you are looking for doesn't exist or has been moved.</p>
    <router-link to="/" class="btn-primary">Return to Dashboard</router-link>
  </div>
</template>

<style scoped>
.error-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  min-height: 400px;
  text-align: center;
}
.error-code { font-size: 72px; color: var(--color-text-secondary); margin: 0; }
.error-title { font-size: 28px; color: var(--color-text-primary); margin: var(--spacing-xs) 0 var(--spacing-md); }
.error-msg { color: var(--color-text-secondary); margin-bottom: var(--spacing-xl); }
.btn-primary { 
  background-color: var(--color-primary); color: white; padding: 10px 20px; border-radius: var(--rounded-md); text-decoration: none; font-weight: 500; display: inline-block;
}
.btn-primary:hover { background-color: var(--color-primary-dark); }
</style>
