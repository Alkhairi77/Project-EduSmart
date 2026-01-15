<template>
  <AdminLayout>
    <div class="subtests-page">
      <!-- Header -->
      <div class="page-header">
        <div class="header-left">
          <h2>Manajemen Subtest</h2>
          <p class="subtitle">Kelola subtest untuk mengorganisir bank soal</p>
        </div>
        <div class="header-actions">
          <button @click="showCreateModal = true" class="btn btn-primary">
            <span class="btn-icon">➕</span>
            Tambah Subtest
          </button>
        </div>
      </div>

      <!-- Statistics -->
      <div class="stats-row">
        <div class="stat-box">
          <div class="stat-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12.4142 5H21C21.5523 5 22 5.44772 22 6V20C22 20.5523 21.5523 21 21 21H3C2.44772 21 2 20.5523 2 20V4C2 3.44772 2.44772 3 3 3H10.4142L12.4142 5ZM8 19H20V11H8V19ZM6 19V10C6 9.44772 6.44772 9 7 9H20V7H11.5858L9.58579 5H4V19H6Z"></path></svg></div>
          <div class="stat-content">
            <div class="stat-value">{{ totalSubtests }}</div>
            <div class="stat-label">Total Subtest</div>
          </div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">✓</div>
          <div class="stat-content">
            <div class="stat-value">{{ activeSubtests }}</div>
            <div class="stat-label">Aktif</div>
          </div>
        </div>
        <div class="stat-box">
          <div class="stat-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M19 22H5C3.34315 22 2 20.6569 2 19V3C2 2.44772 2.44772 2 3 2H17C17.5523 2 18 2.44772 18 3V15H22V19C22 20.6569 20.6569 22 19 22ZM18 17V19C18 19.5523 18.4477 20 19 20C19.5523 20 20 19.5523 20 19V17H18ZM16 20V4H4V19C4 19.5523 4.44772 20 5 20H16ZM6 7H14V9H6V7ZM6 11H14V13H6V11ZM6 15H11V17H6V15Z"></path></svg></div>
          <div class="stat-content">
            <div class="stat-value">{{ totalQuestions }}</div>
            <div class="stat-label">Total Soal</div>
          </div>
        </div>
        <div class="stat-box">
          <div class="stat-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M17.6177 5.9681L19.0711 4.51472L20.4853 5.92893L19.0319 7.38231C20.2635 8.92199 21 10.875 21 13C21 17.9706 16.9706 22 12 22C7.02944 22 3 17.9706 3 13C3 8.02944 7.02944 4 12 4C14.125 4 16.078 4.73647 17.6177 5.9681ZM12 20C15.866 20 19 16.866 19 13C19 9.13401 15.866 6 12 6C8.13401 6 5 9.13401 5 13C5 16.866 8.13401 20 12 20ZM11 8H13V14H11V8ZM8 1H16V3H8V1Z"></path></svg></div>
          <div class="stat-content">
            <div class="stat-value">{{ totalDuration }}</div>
            <div class="stat-label">Total Durasi (menit)</div>
          </div>
        </div>
      </div>

      <!-- Subtests List -->
      <div class="subtests-container">
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Memuat subtest...</p>
        </div>
        
        <div v-else-if="subtests.length === 0" class="empty-state">
          <div class="empty-icon">📝</div>
          <h3>Belum ada subtest</h3>
          <p>Buat subtest untuk mengorganisir soal-soal ujian</p>
          <button @click="showCreateModal = true" class="btn btn-primary">
            Tambah Subtest
          </button>
        </div>
        
        <div v-else class="subtests-grid">
          <div v-for="subtest in subtests" :key="subtest.id" class="subtest-card">
            <div class="card-header">
              <div class="card-title-section">
                <h3>{{ subtest.name }}</h3>
                <span class="badge" :class="subtest.is_active ? 'badge-success' : 'badge-secondary'">
                  {{ subtest.is_active ? 'Aktif' : 'Nonaktif' }}
                </span>
              </div>
              <div class="card-actions">
                <button @click="editSubtest(subtest)" class="btn-icon" title="Edit">
                  ✏️
                </button>
                <button @click="toggleSubtestStatus(subtest)" class="btn-icon" :title="subtest.is_active ? 'Nonaktifkan' : 'Aktifkan'">
                  {{ subtest.is_active ? '👁️' : '👁️‍🗨️' }}
                </button>
                <button @click="deleteSubtest(subtest)" class="btn-icon danger" title="Hapus">
                  🗑️
                </button>
              </div>
            </div>
            
            <div class="card-body">
              <p class="description">{{ subtest.description || 'Tidak ada deskripsi' }}</p>
              
              <div class="subtest-stats">
                <div class="stat-item">
                  <span class="stat-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M17.6177 5.9681L19.0711 4.51472L20.4853 5.92893L19.0319 7.38231C20.2635 8.92199 21 10.875 21 13C21 17.9706 16.9706 22 12 22C7.02944 22 3 17.9706 3 13C3 8.02944 7.02944 4 12 4C14.125 4 16.078 4.73647 17.6177 5.9681ZM12 20C15.866 20 19 16.866 19 13C19 9.13401 15.866 6 12 6C8.13401 6 5 9.13401 5 13C5 16.866 8.13401 20 12 20ZM11 8H13V14H11V8ZM8 1H16V3H8V1Z"></path></svg></span>
                  <span class="stat-text">{{ subtest.duration_minutes }} menit</span>
                </div>
                <div class="stat-item">
                  <span class="stat-icon">
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M19 22H5C3.34315 22 2 20.6569 2 19V3C2 2.44772 2.44772 2 3 2H17C17.5523 2 18 2.44772 18 3V15H22V19C22 20.6569 20.6569 22 19 22ZM18 17V19C18 19.5523 18.4477 20 19 20C19.5523 20 20 19.5523 20 19V17H18ZM16 20V4H4V19C4 19.5523 4.44772 20 5 20H16ZM6 7H14V9H6V7ZM6 11H14V13H6V11ZM6 15H11V17H6V15Z"></path></svg>
                  </span>
                  <span class="stat-text">{{ subtest.question_count || 0 }} soal</span>
                </div>
              </div>
            </div>
            
            <div class="card-footer">
              <div class="footer-info">
                <span class="timestamp">Dibuat: {{ formatDate(subtest.created_at) }}</span>
              </div>
              <div class="footer-actions">
                <router-link 
                  :to="`/admin/questions?subtest=${subtest.id}`" 
                  class="btn btn-sm btn-outline"
                >
                  Lihat Soal
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Create/Edit Modal -->
      <div v-if="showCreateModal" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h3>{{ editingSubtest ? 'Edit Subtest' : 'Tambah Subtest Baru' }}</h3>
            <button @click="closeModal" class="modal-close">✕</button>
          </div>
          
          <div class="modal-body">
            <form @submit.prevent="saveSubtest">
              <div class="form-group">
                <label>Nama Subtest <span class="required">*</span></label>
                <input 
                  v-model="subtestForm.name" 
                  type="text"
                  class="form-input"
                  placeholder="Contoh: Tes Potensi Skolastik"
                  required
                />
              </div>

              <div class="form-group">
                <label>Deskripsi</label>
                <textarea 
                  v-model="subtestForm.description" 
                  class="form-textarea"
                  rows="4"
                  placeholder="Deskripsi singkat tentang subtest ini..."
                ></textarea>
              </div>

              <div class="form-grid">
                <div class="form-group">
                  <label>Durasi (menit) <span class="required">*</span></label>
                  <input 
                    v-model.number="subtestForm.duration_minutes" 
                    type="number"
                    min="1"
                    max="300"
                    class="form-input"
                    required
                  />
                  <small class="help-text">Durasi waktu pengerjaan untuk subtest ini</small>
                </div>

                <div class="form-group">
                  <label>Status</label>
                  <select v-model="subtestForm.is_active" class="form-select">
                    <option :value="true">Aktif</option>
                    <option :value="false">Nonaktif</option>
                  </select>
                  <small class="help-text">Hanya subtest aktif yang bisa digunakan</small>
                </div>
              </div>
            </form>
          </div>
          
          <div class="modal-footer">
            <button @click="closeModal" class="btn btn-secondary">
              Batal
            </button>
            <button 
              @click="saveSubtest" 
              class="btn btn-primary"
              :disabled="saving"
            >
              {{ saving ? 'Menyimpan...' : 'Simpan' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Delete Confirmation Modal -->
      <div v-if="showDeleteConfirm" class="modal-overlay" @click="showDeleteConfirm = false">
        <div class="modal-content small" @click.stop>
          <div class="modal-header">
            <h3>Konfirmasi Hapus</h3>
            <button @click="showDeleteConfirm = false" class="modal-close">✕</button>
          </div>
          
          <div class="modal-body">
            <div class="warning-box">
              <div class="warning-icon">⚠️</div>
              <div class="warning-content">
                <p><strong>Apakah Anda yakin ingin menghapus subtest ini?</strong></p>
                <p class="subtest-name">{{ deletingSubtest?.name }}</p>
                <p class="warning-text">
                  Semua soal yang terkait dengan subtest ini akan tetap ada, 
                  tetapi tidak akan memiliki kategori subtest.
                </p>
              </div>
            </div>
          </div>
          
          <div class="modal-footer">
            <button @click="showDeleteConfirm = false" class="btn btn-secondary">
              Batal
            </button>
            <button 
              @click="confirmDelete" 
              class="btn btn-danger"
              :disabled="deleting"
            >
              {{ deleting ? 'Menghapus...' : 'Hapus' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { examsService, questionsService } from '../services/api'
import AdminLayout from '../components/AdminLayout.vue'
import { useAdminNotifications } from '../utils/adminNotifications'

const { notify, confirmDialog } = useAdminNotifications()

// Data
const subtests = ref([])
const loading = ref(false)
const saving = ref(false)
const deleting = ref(false)

// Modals
const showCreateModal = ref(false)
const showDeleteConfirm = ref(false)
const editingSubtest = ref(null)
const deletingSubtest = ref(null)

// Form
const subtestForm = ref({
  name: '',
  description: '',
  duration_minutes: 60,
  is_active: true
})

// Computed
const totalSubtests = computed(() => subtests.value.length)
const activeSubtests = computed(() => subtests.value.filter(s => s.is_active).length)
const totalQuestions = computed(() => {
  return subtests.value.reduce((sum, s) => sum + (s.question_count || 0), 0)
})
const totalDuration = computed(() => {
  return subtests.value.reduce((sum, s) => sum + (s.duration_minutes || 0), 0)
})

// Methods
onMounted(async () => {
  await loadSubtests()
})

const loadSubtests = async () => {
  loading.value = true
  try {
    const result = await examsService.getSubtests()
    if (result.success) {
      const data = result.data
      subtests.value = Array.isArray(data) ? data : (data?.results || [])
      
      // Load question count for each subtest
      await Promise.all(
        subtests.value.map(async (subtest) => {
          const questionsResult = await questionsService.getQuestions(subtest.id)
          if (questionsResult.success) {
            const questions = questionsResult.data.results || questionsResult.data
            subtest.question_count = Array.isArray(questions) ? questions.length : 0
          }
        })
      )
    }
  } catch (error) {
    console.error('Error loading subtests:', error)
  } finally {
    loading.value = false
  }
}

const editSubtest = (subtest) => {
  editingSubtest.value = subtest
  subtestForm.value = {
    name: subtest.name,
    description: subtest.description || '',
    duration_minutes: subtest.duration_minutes,
    is_active: subtest.is_active
  }
  showCreateModal.value = true
}

const closeModal = () => {
  showCreateModal.value = false
  editingSubtest.value = null
  subtestForm.value = {
    name: '',
    description: '',
    duration_minutes: 60,
    is_active: true
  }
}

const saveSubtest = async () => {
  if (!subtestForm.value.name || !subtestForm.value.duration_minutes) {
    notify?.({ type: 'warning', title: 'Lengkapi Data', message: 'Nama dan durasi harus diisi' })
    return
  }

  saving.value = true
  try {
    const result = editingSubtest.value 
      ? await examsService.updateSubtest(editingSubtest.value.id, subtestForm.value)
      : await examsService.createSubtest(subtestForm.value)

    if (result.success) {
      await loadSubtests()
      closeModal()
      notify?.({
        type: 'success',
        title: 'Berhasil',
        message: editingSubtest.value ? 'Subtest berhasil diupdate' : 'Subtest berhasil ditambahkan'
      })
    } else {
      notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menyimpan subtest: ' + result.error })
    }
  } catch (error) {
    console.error('Error saving subtest:', error)
    notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menyimpan subtest' })
  } finally {
    saving.value = false
  }
}

const toggleSubtestStatus = async (subtest) => {
  try {
    const result = await examsService.updateSubtest(subtest.id, {
      is_active: !subtest.is_active
    })
    if (result.success) {
      await loadSubtests()
    }
  } catch (error) {
    console.error('Error toggling subtest status:', error)
  }
}

const deleteSubtest = (subtest) => {
  deletingSubtest.value = subtest
  showDeleteConfirm.value = true
}

const confirmDelete = async () => {
  if (!deletingSubtest.value) return

  if (confirmDialog) {
    const ok = await confirmDialog({
      title: 'Hapus Subtest',
      message: `Yakin ingin menghapus subtest "${deletingSubtest.value.name}"?`,
      okText: 'Ya, hapus',
      cancelText: 'Batal'
    })
    if (!ok) return
  }

  deleting.value = true
  try {
    const result = await examsService.deleteSubtest(deletingSubtest.value.id)
    if (result.success) {
      await loadSubtests()
      showDeleteConfirm.value = false
      deletingSubtest.value = null
      notify?.({ type: 'success', title: 'Berhasil', message: 'Subtest berhasil dihapus' })
    } else {
      notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menghapus subtest: ' + result.error })
    }
  } catch (error) {
    console.error('Error deleting subtest:', error)
    notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menghapus subtest' })
  } finally {
    deleting.value = false
  }
}

// Helpers
const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleDateString('id-ID', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}
</script>

<style scoped>
.subtests-page {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 2rem;
}

.header-left h2 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
  font-size: 1.8rem;
}

.subtitle {
  color: #666;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 1rem;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  text-decoration: none;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background: #5a6268;
}

.btn-danger {
  background: #ef4444;
  color: white;
}

.btn-danger:hover {
  background: #dc2626;
}

.btn-outline {
  background: white;
  color: #667eea;
  border: 1px solid #667eea;
}

.btn-outline:hover {
  background: #667eea;
  color: white;
}

.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
}

.btn-icon {
  font-size: 1.2rem;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stat-box {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  display: flex;
  align-items: center;
  gap: 1.5rem;
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-box:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.12);
}

.stat-icon {
  font-size: 3rem;
  color: #667eea;
  width: 70px;
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  background: rgba(102, 126, 234, 0.1);
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #2c3e50;
  margin-bottom: 0.25rem;
}

.stat-label {
  color: #666;
  font-size: 0.9rem;
}

.subtests-container {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  padding: 1.5rem;
}

.loading-state, .empty-state {
  text-align: center;
  padding: 3rem;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.empty-state h3 {
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.empty-state p {
  color: #666;
  margin-bottom: 1.5rem;
}

.subtests-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
}

.subtest-card {
  border: 1px solid #eee;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.2s;
  background: white;
}

.subtest-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  transform: translateY(-2px);
}

.card-header {
  padding: 1.5rem;
  border-bottom: 1px solid #eee;
  background: #f8f9fa;
}

.card-title-section {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 0.75rem;
}

.card-title-section h3 {
  margin: 0;
  font-size: 1.3rem;
  color: #2c3e50;
  flex: 1;
}

.badge {
  display: inline-block;
  padding: 0.3rem 0.8rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
}

.badge-success {
  background: #d1fae5;
  color: #065f46;
}

.badge-secondary {
  background: #f3f4f6;
  color: #6b7280;
}

.card-actions {
  display: flex;
  gap: 0.5rem;
}

.btn-icon {
  background: none;
  border: none;
  font-size: 1.3rem;
  cursor: pointer;
  padding: 0.25rem;
  transition: transform 0.2s;
}

.btn-icon:hover {
  transform: scale(1.2);
}

.btn-icon.danger:hover {
  filter: brightness(0.8);
}

.card-body {
  padding: 1.5rem;
}

.description {
  color: #666;
  line-height: 1.6;
  margin-bottom: 1rem;
  min-height: 3rem;
}

.subtest-stats {
  display: flex;
  gap: 1.5rem;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-item .stat-icon {
  font-size: 1.2rem;
}

.stat-text {
  font-weight: 500;
  color: #2c3e50;
}

.card-footer {
  padding: 1rem 1.5rem;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f8f9fa;
}

.timestamp {
  font-size: 0.85rem;
  color: #666;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 1rem;
}

.modal-content {
  background: white;
  border-radius: 12px;
  max-width: 600px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 8px 24px rgba(0,0,0,0.2);
}

.modal-content.small {
  max-width: 500px;
}

.modal-header {
  padding: 1.5rem;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  margin: 0;
  color: #2c3e50;
}

.modal-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #666;
  transition: color 0.2s;
}

.modal-close:hover {
  color: #e74c3c;
}

.modal-body {
  padding: 1.5rem;
}

.modal-footer {
  padding: 1.5rem;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #2c3e50;
}

.required {
  color: #e74c3c;
}

.form-input, .form-select, .form-textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-family: inherit;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.2s;
}

.form-input:focus, .form-select:focus, .form-textarea:focus {
  border-color: #667eea;
}

.form-textarea {
  resize: vertical;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
}

.help-text {
  display: block;
  margin-top: 0.5rem;
  color: #666;
  font-size: 0.85rem;
}

/* Warning Box */
.warning-box {
  display: flex;
  gap: 1rem;
  padding: 1rem;
  background: #fef3c7;
  border: 1px solid #fbbf24;
  border-radius: 8px;
}

.warning-icon {
  font-size: 2rem;
}

.warning-content p {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
}

.subtest-name {
  font-weight: bold;
  color: #667eea;
  font-size: 1.1rem;
}

.warning-text {
  color: #92400e;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 1rem;
  }

  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .subtests-grid {
    grid-template-columns: 1fr;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .subtest-stats {
    flex-direction: column;
  }
}
</style>
