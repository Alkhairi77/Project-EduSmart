<!-- <template>
  <div class="container">
    <div class="card">
      <h2>Registrasi Siswa</h2>
      <form @submit.prevent="register">
        <div class="form-group">
          <label>Username</label>
          <input 
            v-model="form.username" 
            type="text" 
            class="form-input" 
            required 
            :disabled="loading"
          />
        </div>
        
        <div class="form-group">
          <label>Email</label>
          <input 
            v-model="form.email" 
            type="email" 
            class="form-input" 
            required 
            :disabled="loading"
          />
        </div>
        
        <div class="form-group">
          <label>Nama Depan</label>
          <input 
            v-model="form.first_name" 
            type="text" 
            class="form-input" 
            required 
            :disabled="loading"
          />
        </div>
        
        <div class="form-group">
          <label>Nama Belakang</label>
          <input 
            v-model="form.last_name" 
            type="text" 
            class="form-input" 
            required 
            :disabled="loading"
          />
        </div>
        
        <div class="form-group">
          <label>NIS (Nomor Induk Siswa)</label>
          <input 
            v-model="form.student_id" 
            type="text" 
            class="form-input" 
            :disabled="loading"
          />
        </div>
        
        <div class="form-group">
          <label>Kelas</label>
          <input 
            v-model="form.class_name" 
            type="text" 
            class="form-input" 
            placeholder="Contoh: XII IPA 1"
            :disabled="loading"
          />
        </div>
        
        <div class="form-group">
          <label>Nomor Telepon</label>
          <input 
            v-model="form.phone_number" 
            type="tel" 
            class="form-input" 
            :disabled="loading"
          />
        </div>
        
        <div class="form-group">
          <label>Password</label>
          <input 
            v-model="form.password" 
            type="password" 
            class="form-input" 
            required 
            minlength="8"
            :disabled="loading"
          />
        </div>
        
        <div class="form-group">
          <label>Konfirmasi Password</label>
          <input 
            v-model="form.password_confirm" 
            type="password" 
            class="form-input" 
            required 
            :disabled="loading"
          />
        </div>
        
        <div v-if="error" class="alert alert-error">
          {{ error }}
        </div>
        
        <button 
          type="submit" 
          class="btn btn-primary" 
          :disabled="loading || !isFormValid"
        >
          {{ loading ? 'Mendaftar...' : 'Daftar' }}
        </button>
        
        <p class="mt-3">
          Sudah punya akun? 
          <router-link to="/login" class="text-primary">Login di sini</router-link>
        </p>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import api from '../utils/api'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const error = ref('')

const form = ref({
  username: '',
  email: '',
  first_name: '',
  last_name: '',
  student_id: '',
  class_name: '',
  phone_number: '',
  password: '',
  password_confirm: ''
})

const isFormValid = computed(() => {
  return form.value.username && 
         form.value.email && 
         form.value.first_name && 
         form.value.last_name && 
         form.value.password && 
         form.value.password_confirm &&
         form.value.password === form.value.password_confirm
})

const register = async () => {
  if (form.value.password !== form.value.password_confirm) {
    error.value = 'Password tidak cocok'
    return
  }
  
  loading.value = true
  error.value = ''
  
  try {
    const { data } = await api.post('auth/register/student/', form.value)
    
    // Simpan token dan user data
    userStore.setUser(data.user)
    userStore.setToken(data.access)
    
    // Set Authorization header
    api.defaults.headers.common['Authorization'] = `Bearer ${data.access}`
    
    // Redirect ke dashboard
    router.push('/dashboard')
  } catch (err) {
    console.error('Registration error:', err)
    
    if (err.response?.data) {
      if (typeof err.response.data === 'string') {
        error.value = err.response.data
      } else if (err.response.data.error) {
        error.value = err.response.data.error
      } else if (err.response.data.non_field_errors) {
        error.value = err.response.data.non_field_errors[0]
      } else {
        // Handle field-specific errors
        const fieldErrors = Object.values(err.response.data).flat()
        error.value = fieldErrors.join(', ')
      }
    } else {
      error.value = 'Terjadi kesalahan saat mendaftar'
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.container {
  max-width: 500px;
  margin: 2rem auto;
  padding: 0 1rem;
}

.card {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #333;
}

.form-input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.form-input:focus {
  outline: none;
  border-color: #3498db;
}

.form-input:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
}

.btn {
  width: 100%;
  padding: 0.75rem;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.3s;
}

.btn-primary {
  background-color: #3498db;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #2980b9;
}

.btn:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

.alert {
  padding: 0.75rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.alert-error {
  background-color: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}

.text-primary {
  color: #3498db;
  text-decoration: none;
}

.text-primary:hover {
  text-decoration: underline;
}

.mt-3 {
  margin-top: 1rem;
}
</style>
 -->
