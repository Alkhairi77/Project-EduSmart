import { defineStore } from 'pinia';
import axios from 'axios';
import api from '../utils/api';
import { ref, computed } from 'vue';

// Definisikan interface User berdasarkan UserSerializer di Django
interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  user_type: 'student' | 'admin' | 'teacher';
  // Tambahkan properti lain jika ada
}

export const useAuthStore = defineStore('auth', () => {
  // === STATE ===
  // Mengambil data dari localStorage saat store diinisialisasi
  const accessToken = ref<string | null>(localStorage.getItem('accessToken'));
  const refreshToken = ref<string | null>(localStorage.getItem('refreshToken'));
  const user = ref<User | null>(JSON.parse(localStorage.getItem('user') || 'null'));

  // === GETTERS ===
  const isAuthenticated = computed(() => !!accessToken.value);
  const currentUser = computed(() => user.value);

  // Atur header default Axios jika token ada saat aplikasi dimuat
  if (accessToken.value) {
    axios.defaults.headers.common['Authorization'] = `Bearer ${accessToken.value}`;
  }

  // === ACTIONS ===

  /**
   * Mengirim permintaan login dan menyimpan token jika berhasil.
   */
  async function login(payload: { username: string; password: string }): Promise<void> {
    try {
      const response = await api.post('auth/login/', {
        username: payload.username,
        password: payload.password,
      });

      const { access, refresh, user: userData } = response.data;

      // Simpan ke state
      accessToken.value = access;
      refreshToken.value = refresh;
      user.value = userData;

      // Simpan ke localStorage untuk persistensi
      localStorage.setItem('accessToken', access);
      localStorage.setItem('refreshToken', refresh);
      localStorage.setItem('user', JSON.stringify(userData));
      // also align with api interceptor keys
      localStorage.setItem('token', access);
      localStorage.setItem('refresh', refresh);

      // Atur header Authorization default untuk semua permintaan Axios berikutnya
      axios.defaults.headers.common['Authorization'] = `Bearer ${access}`;
      
    } catch (error) {
      console.error('Login failed:', error);
      // Lemparkan error agar bisa ditangani di komponen
      throw error;
    }
  }

  /**
   * Mengirim permintaan registrasi user baru.
   */
  async function register(payload: any): Promise<any> {
    try {
      const response = await api.post('auth/register/student/', payload);
      const { access, refresh, user: userData } = response.data;

      // Simpan ke state
      accessToken.value = access;
      refreshToken.value = refresh;
      user.value = userData;

      // Simpan ke localStorage
      localStorage.setItem('accessToken', access);
      localStorage.setItem('refreshToken', refresh);
      localStorage.setItem('user', JSON.stringify(userData));
      // align with api interceptor keys
      localStorage.setItem('token', access);
      localStorage.setItem('refresh', refresh);

      axios.defaults.headers.common['Authorization'] = `Bearer ${access}`;
      return response.data;
    } catch (error: any) {
      // Pastikan error dari axios di-propagate dengan bentuk yang konsisten
      if (error.response) {
        throw error;
      }
      console.error('Registration failed:', error);
      throw error;
    }
  }

  /**
   * Menghapus token dari state, localStorage, dan header Axios.
   */
  async function logout(): Promise<void> {
    try {
        if (refreshToken.value) {
            // Beritahu backend untuk blacklist token
            await axios.post('/api/auth/logout/', { refresh: refreshToken.value });
        }
    } catch (error) {
        console.error('Backend logout failed, proceeding with frontend logout:', error);
    } finally {
        // Hapus data dari state
        accessToken.value = null;
        refreshToken.value = null;
        user.value = null;

        // Hapus data dari localStorage
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        localStorage.removeItem('user');

        // Hapus header Authorization
        delete axios.defaults.headers.common['Authorization'];
    }
  }

  return {
    accessToken,
    refreshToken,
    user,
    isAuthenticated,
    currentUser,
    login,
    register,
    logout,
  };
});
