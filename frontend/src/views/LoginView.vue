<template>
  <!-- <div class="login-container">
    <div class="login-card">
      <h2>Login</h2>
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label for="username">Username</label>
          <input type="text" id="username" v-model="username" required />
        </div>
        <div class="form-group">
          <label for="password">Password</label>
          <input type="password" id="password" v-model="password" required />
        </div>
        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>
        <button type="submit" class="submit-btn" :disabled="isLoading">
          {{ isLoading ? 'Logging in...' : 'Login' }}
        </button>
      </form>
      <div class="switch-view">
        <p>
          Belum punya akun?
          <router-link to="/register">Daftar di sini</router-link>
        </p>
      </div>
    </div>
  </div> -->
</template>

<!-- <script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

const username = ref('');
const password = ref('');
const errorMessage = ref<string | null>(null);
const isLoading = ref(false);

const authStore = useAuthStore();
const router = useRouter();

const handleLogin = async () => {
  errorMessage.value = null;
  isLoading.value = true;
  try {
    await authStore.login({
      username: username.value,
      password: password.value,
    });
    // Arahkan ke dashboard setelah login berhasil
    router.push('/dashboard');
  } catch (error: any) {
    if (error.response && error.response.data) {
        const errorData = error.response.data;
        // Menampilkan pesan error spesifik dari backend
        if (errorData.detail) {
            errorMessage.value = errorData.detail;
        } else if (typeof errorData === 'object') {
            // Menangani error validasi (misal: {'username': ['...'], 'password': ['...']})
            errorMessage.value = Object.values(errorData).flat().join(' ');
        } else {
            errorMessage.value = 'Login gagal. Silakan coba lagi.';
        }
    } else {
        errorMessage.value = 'Terjadi kesalahan pada server.';
    }
    console.error(error);
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  background-color: #f4f7f6;
}

.login-card {
  width: 100%;
  max-width: 400px;
  padding: 2rem;
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

h2 {
  text-align: center;
  margin-bottom: 1.5rem;
  color: #333;
}

.form-group {
  margin-bottom: 1rem;
}

label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #555;
}

input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  box-sizing: border-box;
}

.error-message {
  background-color: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
  padding: 0.75rem;
  border-radius: 4px;
  margin-bottom: 1rem;
  text-align: center;
}

.submit-btn {
  width: 100%;
  padding: 0.75rem;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.2s;
}

.submit-btn:disabled {
  background-color: #a0cfff;
  cursor: not-allowed;
}

.submit-btn:hover:not(:disabled) {
  background-color: #0056b3;
}

.switch-view {
  text-align: center;
  margin-top: 1rem;
}

.switch-view p {
  margin: 0;
  color: #555;
}

.switch-view a {
  color: #007bff;
  text-decoration: none;
  font-weight: 500;
}
</style> -->
