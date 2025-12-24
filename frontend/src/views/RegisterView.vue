<template>
  <div class="register-container">
    <div class="register-card">
      <div class="register-header">
        <img src="@/assets/images/logo1.png" alt="EduSmart Logo" class="register-logo">
        <h2>Registrasi Akun Baru</h2>
      </div>
      <div v-if="successMessage" class="success-message">
        {{ successMessage }} <br/>
        <router-link to="/login">Silakan Login</router-link>
      </div>
      <form v-else @submit.prevent="handleRegister">
        <div class="form-group">
          <label for="username">Username</label>
          <input type="text" id="username" v-model="formData.username" required />
        </div>
        <div class="form-group">
          <label for="email">Email</label>
          <input type="email" id="email" v-model="formData.email" required />
        </div>
        <div class="form-group">
          <label for="first_name">Nama Depan</label>
          <input type="text" id="first_name" v-model="formData.first_name" required />
        </div>
        <div class="form-group">
          <label for="last_name">Nama Belakang</label>
          <input type="text" id="last_name" v-model="formData.last_name" required />
        </div>
        <div class="form-group">
          <label for="student_id">NIS (Nomor Induk Siswa)</label>
          <input type="text" id="student_id" v-model="formData.student_id" />
        </div>
        <div class="form-group">
          <label for="class_name">Kelas</label>
          <input type="text" id="class_name" v-model="formData.class_name" placeholder="Contoh: XII IPA 1" />
        </div>
        <div class="form-group">
          <label for="phone_number">Nomor Telepon</label>
          <input type="tel" id="phone_number" v-model="formData.phone_number" />
        </div>
        <div class="form-group">
          <label for="password">Password</label>
          <input type="password" id="password" v-model="formData.password" required />
        </div>
        <div class="form-group">
          <label for="password_confirm">Konfirmasi Password</label>
          <input type="password" id="password_confirm" v-model="formData.password_confirm" required />
        </div>

        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>

        <button type="submit" class="submit-btn" :disabled="isLoading">
          {{ isLoading ? 'Mendaftarkan...' : 'Daftar' }}
        </button>
      </form>
      <div v-if="!successMessage" class="switch-view">
        <p>
          Sudah punya akun?
          <router-link to="/login">Login di sini</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import { useUserStore } from '@/stores/user';
import api from '@/utils/api';
import axios from 'axios';

const formData = reactive({
  username: '',
  email: '',
  first_name: '',
  last_name: '',
  student_id: '',
  class_name: '',
  phone_number: '',
  password: '',
  password_confirm: '',
  user_type: 'student',
});

const errorMessage = ref<string | null>(null);
const successMessage = ref<string | null>(null);
const isLoading = ref(false);

const userStore = useUserStore();
const router = useRouter();

const handleRegister = async () => {
  errorMessage.value = null;
  isLoading.value = true;

  if (formData.password !== formData.password_confirm) {
    errorMessage.value = 'Password dan konfirmasi password tidak cocok.';
    isLoading.value = false;
    return;
  }

  try {
    const response = await api.post('auth/register/student/', formData);
    const { access, refresh, user: userData } = response.data;

    // Sync to useUserStore (the main auth store used by router and components)
    userStore.token = access;
    userStore.user = userData;
    
    // Save to localStorage
    localStorage.setItem('token', access);
    localStorage.setItem('refresh', refresh);
    localStorage.setItem('user', JSON.stringify(userData));
    localStorage.setItem('accessToken', access);
    localStorage.setItem('refreshToken', refresh);
    
    // Set Authorization header
    axios.defaults.headers.common['Authorization'] = `Bearer ${access}`;
    
    // Redirect to dashboard
    router.push('/dashboard');
  } catch (error: any) {
    if (error.response && error.response.data) {
      const errorData = error.response.data;
      errorMessage.value = Object.entries(errorData)
        .map(([field, errors]) => `${field}: ${(errors as string[]).join(' ')}`)
        .join('; ');
    } else {
      errorMessage.value = 'Registrasi gagal. Silakan coba lagi.';
    }
    console.error(error);
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 2rem 0;
  background-color: #f4f7f6;
  min-height: 90vh;
}

.register-card {
  width: 100%;
  max-width: 450px;
  padding: 2rem;
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.register-header {
  text-align: center;
  margin-bottom: 1.5rem;
}

.register-logo {
  height: 60px;
  width: auto;
  object-fit: contain;
  margin-bottom: 1rem;
  display: block;
  margin-left: auto;
  margin-right: auto;
}

h2 {
  text-align: center;
  margin: 0 0 1.5rem 0;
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

.error-message,
.success-message {
  padding: 0.75rem;
  border-radius: 4px;
  margin-bottom: 1rem;
  text-align: center;
}

.error-message {
  background-color: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}

.success-message {
  background-color: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.submit-btn {
  width: 100%;
  padding: 0.75rem;
  background-color: #28a745;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.2s;
}

.submit-btn:disabled {
  background-color: #82d895;
  cursor: not-allowed;
}

.submit-btn:hover:not(:disabled) {
  background-color: #218838;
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
</style>
