<template>
  <AdminLayout>
    <div class="exams-page">
      <!-- Header -->
      <div class="page-header">
        <div class="header-left">
          <h2>Manajemen Ujian</h2>
          <p class="subtitle">Kelola ujian dan jadwal pelaksanaan</p>
        </div>
        <div class="header-actions">
          <button @click="showCreateModal = true" class="btn btn-primary">
            ➕ Buat Ujian
          </button>
        </div>
      </div>

      <!-- Statistics -->
      <div class="stats-row">
        <div class="stat-box">
          <div class="stat-icon">📋</div>
          <div class="stat-content">
            <div class="stat-value">{{ totalExams }}</div>
            <div class="stat-label">Total Ujian</div>
          </div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">✓</div>
          <div class="stat-content">
            <div class="stat-value">{{ activeExams }}</div>
            <div class="stat-label">Ujian Aktif</div>
          </div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">👥</div>
          <div class="stat-content">
            <div class="stat-value">{{ totalParticipants }}</div>
            <div class="stat-label">Total Peserta</div>
          </div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">📊</div>
          <div class="stat-content">
            <div class="stat-value">{{ completedExams }}</div>
            <div class="stat-label">Ujian Selesai</div>
          </div>
        </div>
      </div>

      <!-- Filters -->
      <div class="filters-row">
        <input 
          v-model="filterSearch" 
          type="text" 
          placeholder="Cari ujian..." 
          class="filter-input"
        />
        <select v-model="filterStatus" class="filter-select">
          <option value="">Semua Status</option>
          <option value="active">Aktif</option>
          <option value="completed">Selesai</option>
          <option value="draft">Draft</option>
        </select>
      </div>

      <!-- Exams List -->
      <div class="exams-container">
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Memuat ujian...</p>
        </div>
        
        <div v-else-if="filteredExams.length === 0" class="empty-state">
          <div class="empty-icon">📋</div>
          <h3>Belum ada ujian</h3>
          <p>Buat ujian baru untuk memulai pelaksanaan ujian</p>
          <button @click="showCreateModal = true" class="btn btn-primary">
            ➕ Buat Ujian
          </button>
        </div>
        
        <div v-else class="exams-table-wrapper">
          <table class="exams-table">
            <thead>
              <tr>
                <th>Nama Ujian</th>
                <th>Subtest</th>
                <th>Jadwal</th>
                <th>Status</th>
                <th>Peserta</th>
                <th>Aksi</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="exam in filteredExams" :key="exam.id" class="exam-row">
                <td class="exam-name">
                  <strong>{{ exam.name }}</strong>
                  <p class="exam-desc">{{ exam.description || '-' }}</p>
                </td>
                <td>
                  <span class="badge badge-info">
                    {{ exam.subtests?.length || 0 }} subtest
                  </span>
                </td>
                <td class="exam-schedule">
                  <div class="schedule-time">
                    <strong>{{ formatDate(exam.start_time) }}</strong>
                    <span>{{ formatTime(exam.start_time) }} - {{ formatTime(exam.end_time) }}</span>
                  </div>
                </td>
                <td>
                  <span class="badge" :class="getStatusClass(exam.status)">
                    {{ getStatusLabel(exam.status) }}
                  </span>
                </td>
                <td class="text-center">
                  <strong>{{ exam.participant_count || 0 }}</strong>
                </td>
                <td class="exam-actions">
                  <button @click="editExam(exam)" class="btn-icon" title="Edit">✏️</button>
                  <button @click="deleteExam(exam)" class="btn-icon danger" title="Hapus">🗑️</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Create/Edit Modal -->
      <div v-if="showCreateModal" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h3>{{ editingExam ? 'Edit Ujian' : 'Buat Ujian Baru' }}</h3>
            <button @click="closeModal" class="modal-close">✕</button>
          </div>
          
          <div class="modal-body">
            <div class="form-group">
              <label>Nama Ujian <span class="required">*</span></label>
              <input v-model="examForm.name" type="text" class="form-input" placeholder="Masukkan nama ujian">
            </div>

            <div class="form-group">
              <label>Deskripsi</label>
              <textarea v-model="examForm.description" class="form-textarea" placeholder="Deskripsi ujian (opsional)"></textarea>
            </div>

            <div class="form-grid">
              <div class="form-group">
                <label>Waktu Mulai <span class="required">*</span></label>
                <input v-model="examForm.start_time" type="datetime-local" class="form-input">
              </div>
              <div class="form-group">
                <label>Waktu Selesai <span class="required">*</span></label>
                <input v-model="examForm.end_time" type="datetime-local" class="form-input">
              </div>
            </div>

            <div class="form-group">
              <label>Subtest <span class="required">*</span></label>
              <div class="subtest-select">
                <div 
                  v-for="subtest in subtests" 
                  :key="subtest.id"
                  class="subtest-checkbox"
                >
                  <input 
                    :id="`subtest-${subtest.id}`"
                    type="checkbox" 
                    :value="subtest.id"
                    v-model="examForm.subtests"
                  />
                  <label :for="`subtest-${subtest.id}`">{{ subtest.name }}</label>
                </div>
              </div>
            </div>

            <div class="form-grid">
              <div class="form-group">
                <label>Status <span class="required">*</span></label>
                <select v-model="examForm.status" class="form-select">
                  <option value="draft">Draft</option>
                  <option value="active">Aktif</option>
                  <option value="completed">Selesai</option>
                </select>
              </div>
              <div class="form-group">
                <label>Max Percobaan <span class="required">*</span></label>
                <input v-model.number="examForm.max_attempts" type="number" class="form-input" min="1">
              </div>
            </div>
          </div>
          
          <div class="modal-footer">
            <button @click="closeModal" class="btn btn-secondary">Batal</button>
            <button @click="saveExam" class="btn btn-primary" :disabled="saving">
              {{ saving ? 'Menyimpan...' : 'Simpan' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Delete Confirmation Modal -->
      <div v-if="showDeleteConfirm" class="modal-overlay" @click="showDeleteConfirm = false">
        <div class="modal-content small" @click.stop>
          <div class="modal-header">
            <h3>Hapus Ujian</h3>
          </div>
          
          <div class="modal-body">
            <div class="warning-box">
              <div class="warning-icon">⚠️</div>
              <div class="warning-content">
                <p><strong>Yakin ingin menghapus ujian ini?</strong></p>
                <p class="warning-text">
                  Data ujian "<span class="exam-name">{{ deletingExam?.name }}</span>" 
                  dan semua data terkait akan dihapus permanen.
                </p>
              </div>
            </div>
          </div>
          
          <div class="modal-footer">
            <button @click="showDeleteConfirm = false" class="btn btn-secondary">Batal</button>
            <button @click="confirmDelete" class="btn btn-danger" :disabled="deleting">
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
const exams = ref([])
const subtests = ref([])
const loading = ref(false)
const saving = ref(false)
const deleting = ref(false)

// Filters
const filterSearch = ref('')
const filterStatus = ref('')

// Modals
const showCreateModal = ref(false)
const showDeleteConfirm = ref(false)
const editingExam = ref(null)
const deletingExam = ref(null)

// Form
const examForm = ref({
  name: '',
  description: '',
  start_time: '',
  end_time: '',
  status: 'draft',
  subtests: [],
  max_attempts: 1
})

// Computed
const totalExams = computed(() => exams.value.length)
const activeExams = computed(() => exams.value.filter(e => e.status === 'active').length)
const completedExams = computed(() => exams.value.filter(e => e.status === 'completed').length)
const totalParticipants = computed(() => {
  return exams.value.reduce((sum, e) => sum + (e.participant_count || 0), 0)
})

const filteredExams = computed(() => {
  let result = exams.value
  
  if (filterSearch.value) {
    const search = filterSearch.value.toLowerCase()
    result = result.filter(e => 
      e.name.toLowerCase().includes(search) ||
      e.description?.toLowerCase().includes(search)
    )
  }
  
  if (filterStatus.value) {
    result = result.filter(e => e.status === filterStatus.value)
  }
  
  return result
})

// Methods
onMounted(async () => {
  await loadExams()
  await loadSubtests()
})

const loadExams = async () => {
  loading.value = true
  try {
    const result = await examsService.getExams()
    if (result.success) {
      const data = result.data
      exams.value = Array.isArray(data) ? data : (data?.results || [])
    }
  } catch (error) {
    console.error('Error loading exams:', error)
  } finally {
    loading.value = false
  }
}

const loadSubtests = async () => {
  try {
    const result = await examsService.getSubtests()
    if (result.success) {
      const data = result.data
      subtests.value = Array.isArray(data) ? data : (data?.results || [])
    }
  } catch (error) {
    console.error('Error loading subtests:', error)
  }
}

const editExam = (exam) => {
  editingExam.value = exam
  examForm.value = {
    name: exam.name,
    description: exam.description || '',
    start_time: exam.start_time || '',
    end_time: exam.end_time || '',
    status: exam.status || 'draft',
    subtests: exam.subtests?.map(s => s.id) || [],
    max_attempts: exam.max_attempts || 1
  }
  showCreateModal.value = true
}

const closeModal = () => {
  showCreateModal.value = false
  editingExam.value = null
  examForm.value = {
    name: '',
    description: '',
    start_time: '',
    end_time: '',
    status: 'draft',
    subtests: [],
    max_attempts: 1
  }
}

const saveExam = async () => {
  if (!examForm.value.name || !examForm.value.start_time || !examForm.value.end_time) {
    notify?.({ type: 'warning', title: 'Lengkapi Data', message: 'Nama, waktu mulai, dan waktu selesai harus diisi' })
    return
  }

  saving.value = true
  try {
    const payload = {
      name: examForm.value.name,
      description: examForm.value.description,
      start_time: examForm.value.start_time,
      end_time: examForm.value.end_time,
      status: examForm.value.status,
      subtests: examForm.value.subtests,
      max_attempts: examForm.value.max_attempts
    }

    const result = editingExam.value 
      ? await examsService.updateExam(editingExam.value.id, payload)
      : await examsService.createExam(payload)

    if (result.success) {
      await loadExams()
      closeModal()
      notify?.({
        type: 'success',
        title: 'Berhasil',
        message: editingExam.value ? 'Ujian berhasil diupdate' : 'Ujian berhasil ditambahkan'
      })
    } else {
      notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menyimpan ujian: ' + result.error })
    }
  } catch (error) {
    console.error('Error saving exam:', error)
    notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menyimpan ujian' })
  } finally {
    saving.value = false
  }
}

const deleteExam = (exam) => {
  deletingExam.value = exam
  showDeleteConfirm.value = true
}

const confirmDelete = async () => {
  if (!deletingExam.value) return

  if (confirmDialog) {
    const ok = await confirmDialog({
      title: 'Hapus Ujian',
      message: `Yakin ingin menghapus ujian "${deletingExam.value.name}"?`,
      okText: 'Ya, hapus',
      cancelText: 'Batal'
    })
    if (!ok) return
  }

  deleting.value = true
  try {
    const result = await examsService.deleteExam(deletingExam.value.id)
    if (result.success) {
      await loadExams()
      showDeleteConfirm.value = false
      deletingExam.value = null
      notify?.({ type: 'success', title: 'Berhasil', message: 'Ujian berhasil dihapus' })
    } else {
      notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menghapus ujian: ' + result.error })
    }
  } catch (error) {
    console.error('Error deleting exam:', error)
    notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menghapus ujian' })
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

const formatTime = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleTimeString('id-ID', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getStatusLabel = (status) => {
  const labels = {
    'draft': 'Draft',
    'active': 'Aktif',
    'completed': 'Selesai'
  }
  return labels[status] || status
}

const getStatusClass = (status) => {
  const classes = {
    'draft': 'badge-secondary',
    'active': 'badge-success',
    'completed': 'badge-info'
  }
  return classes[status] || 'badge-secondary'
}
</script>

<style scoped>
.exams-page {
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

.filters-row {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.filter-input, .filter-select {
  padding: 0.75rem 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.2s;
}

.filter-input {
  flex: 1;
  max-width: 300px;
}

.filter-input:focus, .filter-select:focus {
  border-color: #667eea;
}

.exams-container {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  overflow: hidden;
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

.exams-table-wrapper {
  overflow-x: auto;
}

.exams-table {
  width: 100%;
  border-collapse: collapse;
}

.exams-table thead {
  background: #f8f9fa;
  border-bottom: 2px solid #eee;
}

.exams-table th {
  padding: 1rem;
  text-align: left;
  font-weight: 600;
  color: #2c3e50;
}

.exams-table tbody tr {
  border-bottom: 1px solid #eee;
  transition: background 0.2s;
}

.exams-table tbody tr:hover {
  background: #f8f9fa;
}

.exams-table td {
  padding: 1rem;
}

.exam-name {
  font-weight: 600;
  color: #2c3e50;
}

.exam-desc {
  color: #666;
  font-size: 0.9rem;
  margin: 0.25rem 0 0 0;
}

.exam-schedule {
  font-size: 0.9rem;
}

.schedule-time {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.schedule-time strong {
  color: #2c3e50;
}

.schedule-time span {
  color: #666;
}

.badge {
  display: inline-block;
  padding: 0.4rem 0.8rem;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 500;
}

.badge-success {
  background: #d1fae5;
  color: #065f46;
}

.badge-info {
  background: #dbeafe;
  color: #0c4a6e;
}

.badge-secondary {
  background: #f3f4f6;
  color: #6b7280;
}

.text-center {
  text-align: center;
}

.exam-actions {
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
  max-width: 700px;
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

.subtest-select {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.subtest-checkbox {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.subtest-checkbox input[type="checkbox"] {
  cursor: pointer;
  width: 18px;
  height: 18px;
}

.subtest-checkbox label {
  margin: 0;
  cursor: pointer;
  flex: 1;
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

.exam-name {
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

  .filters-row {
    flex-direction: column;
  }

  .filter-input {
    max-width: 100%;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .exams-table {
    font-size: 0.9rem;
  }

  .exams-table th, .exams-table td {
    padding: 0.75rem;
  }
}
</style>
