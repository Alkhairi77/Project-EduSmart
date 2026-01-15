<template>
  <AdminLayout>
    <div class="students-page">
      <!-- Header -->
      <div class="page-header">
        <div class="header-left">
          <h2>Manajemen Siswa</h2>
          <p class="subtitle">Lihat dan kelola akun siswa terdaftar</p>
        </div>
        <div class="header-actions">
          <button @click="refresh" class="btn btn-primary">↻ Refresh</button>
        </div>
      </div>

      <!-- Statistics -->
      <div class="stats-row">
        <div class="stat-box">
          <div class="stat-icon">📋</div>
          <div class="stat-content">
            <div class="stat-value">{{ totalStudents }}</div>
            <div class="stat-label">Total Siswa</div>
          </div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">✓</div>
          <div class="stat-content">
            <div class="stat-value">{{ activeStudents }}</div>
            <div class="stat-label">Aktif</div>
          </div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">👥</div>
          <div class="stat-content">
            <div class="stat-value">{{ displayedCount }}</div>
            <div class="stat-label">Menampilkan</div>
          </div>
        </div>
      </div>

      <!-- Filters -->
      <div class="filters-row">
        <input v-model="filterSearch" @input="debouncedSearch" type="text" placeholder="Cari siswa..." class="filter-input" />
        <select v-model="filterStatus" class="filter-select">
          <option value="">Semua Status</option>
          <option value="active">Aktif</option>
          <option value="inactive">Nonaktif</option>
        </select>
      </div>

      <!-- Students List -->
      <div class="students-container">
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Memuat siswa...</p>
        </div>

        <div v-else-if="filteredStudents.length === 0" class="empty-state">
          <div class="empty-icon">👥</div>
          <h3>Tidak ada siswa</h3>
          <p>Belum ada siswa yang cocok dengan filter.</p>
        </div>

        <div v-else class="students-table-wrapper">
          <table class="exams-table students-table">
            <thead>
              <tr>
                <th>Nama</th>
                <th>Email</th>
                <th>Terdaftar</th>
                <th>Status</th>
                <th>Aksi</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in pagedStudents" :key="s.id">
                <td class="student-name"><strong>{{ s.first_name }} {{ s.last_name }}</strong><p class="small">ID: {{ s.id }}</p></td>
                <td>{{ s.email }}</td>
                <td>{{ formatDate(s.date_joined) }}</td>
                <td><span class="badge" :class="s.is_active ? 'badge-success' : 'badge-secondary'">{{ s.is_active ? 'Aktif' : 'Nonaktif' }}</span></td>
                <td class="exam-actions">
                  <button @click="viewStudent(s)" class="btn-icon" title="Lihat">👁️</button>
                  <button @click="toggleActive(s)" class="btn-icon" :title="s.is_active ? 'Nonaktifkan' : 'Aktifkan'">{{ s.is_active ? '🔒' : '🔓' }}</button>
                </td>
              </tr>
            </tbody>
          </table>

          <div class="pagination" v-if="totalPages > 1">
            <button @click="changePage(currentPage - 1)" :disabled="currentPage === 1">← Prev</button>
            <span>Halaman {{ currentPage }} dari {{ totalPages }}</span>
            <button @click="changePage(currentPage + 1)" :disabled="currentPage === totalPages">Next →</button>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import AdminLayout from '../components/AdminLayout.vue'
import { authService } from '../services/api'

// Data
const students = ref([])
const loading = ref(false)

// Filters & pagination
const filterSearch = ref('')
const filterStatus = ref('')
const currentPage = ref(1)
const itemsPerPage = 10

onMounted(async () => {
  await loadStudents()
})

const loadStudents = async () => {
  loading.value = true
  try {
    const result = await authService.getStudents()
    if (result.success) {
      const data = result.data
      students.value = Array.isArray(data) ? data : (data?.results || data?.data || [])
    } else {
      students.value = []
      console.error('Gagal memuat siswa:', result.error)
    }
  } catch (err) {
    console.error('Error loading students', err)
    students.value = []
  } finally {
    loading.value = false
  }
}

const filteredStudents = computed(() => {
  let list = students.value
  if (filterSearch.value) {
    const q = filterSearch.value.toLowerCase()
    list = list.filter(s => (`${s.first_name} ${s.last_name}`.toLowerCase().includes(q) || (s.email || '').toLowerCase().includes(q)))
  }
  if (filterStatus.value) {
    if (filterStatus.value === 'active') list = list.filter(s => s.is_active)
    else if (filterStatus.value === 'inactive') list = list.filter(s => !s.is_active)
  }
  return list
})

const totalStudents = computed(() => students.value.length)
const activeStudents = computed(() => students.value.filter(s => s.is_active).length)
const displayedCount = computed(() => filteredStudents.value.length)

const totalPages = computed(() => Math.max(1, Math.ceil(filteredStudents.value.length / itemsPerPage)))

const pagedStudents = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  return filteredStudents.value.slice(start, start + itemsPerPage)
})

const changePage = (page) => {
  if (page >= 1 && page <= totalPages.value) currentPage.value = page
}

const viewStudent = (s) => {
  alert(`Siswa: ${s.first_name} ${s.last_name} (ID: ${s.id})`)
}

const toggleActive = (s) => {
  // Ideally: call backend to toggle; optimistic update for now
  s.is_active = !s.is_active
}

const refresh = async () => {
  await loadStudents()
}

let debounceTimer
const debouncedSearch = () => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    currentPage.value = 1
  }, 300)
}

const formatDate = (d) => {
  if (!d) return '-'
  return new Date(d).toLocaleDateString('id-ID', { year: 'numeric', month: 'short', day: 'numeric' })
}
</script>

<style scoped>
/* Reuse styling similar to Exams.vue */
.students-page { max-width: 1400px; margin: 0 auto }
.page-header { display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:2rem }
.header-left h2 { margin:0 0 0.5rem 0; color:#2c3e50; font-size:1.8rem }
.subtitle { color:#666; margin:0 }
.header-actions { display:flex; gap:1rem }

.btn { display:inline-flex; align-items:center; gap:0.5rem; padding:0.6rem 1rem; border:none; border-radius:8px; font-weight:500; cursor:pointer; transition:all 0.15s }
.btn-primary { background:linear-gradient(135deg,#667eea 0%,#764ba2 100%); color:white }

.stats-row { display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr)); gap:1.5rem; margin-bottom:2rem }
.stat-box { background:white; padding:1.25rem; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,0.08); display:flex; align-items:center; gap:1rem }
.stat-icon { font-size:2.25rem; width:70px; height:70px; display:flex; align-items:center; justify-content:center; border-radius:12px; background:rgba(102,126,234,0.08) }
.stat-content { flex:1 }
.stat-value { font-size:1.75rem; font-weight:bold; color:#2c3e50 }
.stat-label { color:#666; font-size:0.9rem }

.filters-row { display:flex; gap:1rem; margin-bottom:1.5rem }
.filter-input, .filter-select { padding:0.6rem 0.9rem; border:1px solid #ddd; border-radius:8px; outline:none }
.filter-input:focus, .filter-select:focus { border-color:#667eea }

.students-container { background:white; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,0.08); overflow:hidden; padding:0 }
.students-table-wrapper { padding:1rem }
.students-table { width:100%; border-collapse:collapse }
.students-table thead { background:#f8f9fa; border-bottom:2px solid #eee }
.students-table th { padding:1rem; text-align:left; font-weight:600; color:#2c3e50 }
.students-table td { padding:1rem; border-bottom:1px solid #eee }
.student-name .small { margin:0; color:#666; font-size:0.85rem }

.badge { display:inline-block; padding:0.3rem 0.6rem; border-radius:6px; font-size:0.85rem }
.badge-success { background:#d1fae5; color:#065f46 }
.badge-secondary { background:#f3f4f6; color:#6b7280 }

.exam-actions { display:flex; gap:0.5rem }
.btn-icon { background:none; border:none; font-size:1.2rem; cursor:pointer }

.pagination { display:flex; justify-content:center; gap:1rem; padding:1rem }
.loading-state, .empty-state { text-align:center; padding:2.5rem }
.spinner { width:50px; height:50px; border:4px solid #f3f3f3; border-top:4px solid #667eea; border-radius:50%; animation:spin 1s linear infinite; margin:0 auto 1rem }
@keyframes spin { to { transform:rotate(360deg) } }

@media (max-width:768px) {
  .filters-row { flex-direction:column }
}
</style>
