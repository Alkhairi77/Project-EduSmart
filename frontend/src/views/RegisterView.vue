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
          <div class="password-input-container">
            <input 
              :type="showPassword ? 'text' : 'password'" 
              id="password" 
              v-model="formData.password" 
              required 
            />
            <button 
              type="button" 
              @click="showPassword = !showPassword"
              class="password-toggle"
              :title="showPassword ? 'Sembunyikan password' : 'Tampilkan password'"
            >
              <svg v-if="showPassword" xmlns="http://www.w3.org/2000/svg" width="20" height="20" fill="currentColor" viewBox="0 0 16 16">
                <path d="M13.359 11.238C15.06 9.72 16 8 16 8s-3-5.5-8-5.5a7.028 7.028 0 0 0-2.79.588l.77.771A5.944 5.944 0 0 1 8 3.5c2.12 0 3.879 1.168 5.168 2.457A13.134 13.134 0 0 1 14.828 8c-.058.087-.122.183-.195.288-.335.48-.83 1.12-1.465 1.755-.165.165-.337.328-.517.486l.708.709z"/>
                <path d="M11.297 9.176a3.5 3.5 0 0 0-4.474-4.474l.823.823a2.5 2.5 0 0 1 2.829 2.829l.822.822zm-2.943 1.299.822.822a3.5 3.5 0 0 1-4.474-4.474l.823.823a2.5 2.5 0 0 0 2.829 2.829z"/>
                <path d="M3.35 5.47c-.18.16-.353.322-.518.487A13.134 13.134 0 0 0 1.172 8l.195.288c.335.48.83 1.12 1.465 1.755C4.121 11.332 5.881 12.5 8 12.5c.716 0 1.39-.133 2.02-.36l.77.772A7.029 7.029 0 0 1 8 13.5C3 13.5 0 8 0 8s.939-1.721 2.641-3.238l.708.708zm10.296 8.884-12-12 .708-.708 12 12-.708.708z"/>
              </svg>
              <svg v-else xmlns="http://www.w3.org/2000/svg" width="20" height="20" fill="currentColor" viewBox="0 0 16 16">
                <path d="M16 8s-3-5.5-8-5.5S0 8 0 8s3 5.5 8 5.5S16 8 16 8zM1.173 8a13.133 13.133 0 0 1 1.66-2.043C4.12 4.668 5.88 3.5 8 3.5c2.12 0 3.879 1.168 5.168 2.457A13.133 13.133 0 0 1 14.828 8c-.058.087-.122.183-.195.288-.335.48-.83 1.12-1.465 1.755C11.879 11.332 10.119 12.5 8 12.5c-2.12 0-3.879-1.168-5.168-2.457A13.134 13.134 0 0 1 1.172 8z"/>
                <path d="M8 5.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM4.5 8a3.5 3.5 0 1 1 7 0 3.5 3.5 0 0 1-7 0z"/>
              </svg>
            </button>
          </div>
        </div>
        <div class="form-group">
          <label for="password_confirm">Konfirmasi Password</label>
          <div class="password-input-container">
            <input 
              :type="showConfirmPassword ? 'text' : 'password'" 
              id="password_confirm" 
              v-model="formData.password_confirm" 
              required 
            />
            <button 
              type="button" 
              @click="showConfirmPassword = !showConfirmPassword"
              class="password-toggle"
              :title="showConfirmPassword ? 'Sembunyikan password' : 'Tampilkan password'"
            >
              <svg v-if="showConfirmPassword" xmlns="http://www.w3.org/2000/svg" width="20" height="20" fill="currentColor" viewBox="0 0 16 16">
                <path d="M13.359 11.238C15.06 9.72 16 8 16 8s-3-5.5-8-5.5a7.028 7.028 0 0 0-2.79.588l.77.771A5.944 5.944 0 0 1 8 3.5c2.12 0 3.879 1.168 5.168 2.457A13.134 13.134 0 0 1 14.828 8c-.058.087-.122.183-.195.288-.335.48-.83 1.12-1.465 1.755-.165.165-.337.328-.517.486l.708.709z"/>
                <path d="M11.297 9.176a3.5 3.5 0 0 0-4.474-4.474l.823.823a2.5 2.5 0 0 1 2.829 2.829l.822.822zm-2.943 1.299.822.822a3.5 3.5 0 0 1-4.474-4.474l.823.823a2.5 2.5 0 0 0 2.829 2.829z"/>
                <path d="M3.35 5.47c-.18.16-.353.322-.518.487A13.134 13.134 0 0 0 1.172 8l.195.288c.335.48.83 1.12 1.465 1.755C4.121 11.332 5.881 12.5 8 12.5c.716 0 1.39-.133 2.02-.36l.77.772A7.029 7.029 0 0 1 8 13.5C3 13.5 0 8 0 8s.939-1.721 2.641-3.238l.708.708zm10.296 8.884-12-12 .708-.708 12 12-.708.708z"/>
              </svg>
              <svg v-else xmlns="http://www.w3.org/2000/svg" width="20" height="20" fill="currentColor" viewBox="0 0 16 16">
                <path d="M16 8s-3-5.5-8-5.5S0 8 0 8s3 5.5 8 5.5S16 8 16 8zM1.173 8a13.133 13.133 0 0 1 1.66-2.043C4.12 4.668 5.88 3.5 8 3.5c2.12 0 3.879 1.168 5.168 2.457A13.133 13.133 0 0 1 14.828 8c-.058.087-.122.183-.195.288-.335.48-.83 1.12-1.465 1.755C11.879 11.332 10.119 12.5 8 12.5c-2.12 0-3.879-1.168-5.168-2.457A13.134 13.134 0 0 1 1.172 8z"/>
                <path d="M8 5.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM4.5 8a3.5 3.5 0 1 1 7 0 3.5 3.5 0 0 1-7 0z"/>
              </svg>
            </button>
          </div>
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
const showPassword = ref(false);
const showConfirmPassword = ref(false);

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

.password-input-container {
  position: relative;
}

.password-input-container input {
  padding-right: 40px;
}

.password-toggle {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  cursor: pointer;
  color: #666;
  padding: 5px;
  border-radius: 3px;
  transition: color 0.2s ease;
}

.password-toggle:hover {
  color: #333;
  background-color: rgba(0, 0, 0, 0.05);
}
</style>
