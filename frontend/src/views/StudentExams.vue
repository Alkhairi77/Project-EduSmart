<template>
  <div class="container">
    <div class="header-section">
      <h1>Daftar Ujian</h1>
      <button @click="loadExams" class="btn btn-secondary" :disabled="loading">
        {{ loading ? 'Memuat...' : 'Refresh' }}
      </button>
    </div>

    <!-- Filter Section -->
    <div class="filter-section">
      <div class="filter-group">
        <label>Status Ujian:</label>
        <div class="filter-buttons">
          <button
            v-for="status in ['semua', 'akan-datang', 'sedang-berlangsung', 'selesai']"
            :key="status"
            @click="selectedStatus = status"
            :class="['filter-btn', { active: selectedStatus === status }]"
          >
            {{ getStatusLabel(status) }}
            <span class="count">({{ getStatusCount(status) }})</span>
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="loading" class="alert alert-info">
      Memuat daftar ujian...
    </div>
    
    <div v-else-if="filteredExams.length === 0" class="alert alert-warning">
      <h4 v-if="exams.length === 0">Belum ada ujian yang tersedia</h4>
      <h4 v-else>Tidak ada ujian dengan status {{ getStatusLabel(selectedStatus) }}</h4>
      <div style="margin-top: 1rem;">
        <button @click="loadExams" class="btn btn-secondary">🔄 Coba Lagi</button>
      </div>
    </div>
    
    <div v-else class="exams-grid">
      <div v-for="exam in filteredExams" :key="exam.id" class="exam-card">
        <div class="exam-header">
          <h3>{{ exam.name }}</h3>
          <span class="exam-status" :class="getStatusClass(exam)">
            {{ getStatusText(exam) }}
          </span>
        </div>
        
        <div class="exam-content">
          <p class="exam-description">{{ exam.description }}</p>
          
          <div class="exam-timeline">
            <div class="timeline-item">
              <span class="timeline-label">Mulai:</span>
              <span class="timeline-value">{{ formatDateTime(exam.start_time) }}</span>
            </div>
            <div class="timeline-item">
              <span class="timeline-label">Selesai:</span>
              <span class="timeline-value">{{ formatDateTime(exam.end_time) }}</span>
            </div>
          </div>
          
          <div class="exam-details">
            <div class="detail-item">
              <strong>📝 Subtes:</strong>
              <span>{{ getSubtestNames(exam) }}</span>
            </div>
            
            <div class="detail-item">
              <strong>⏱️ Durasi:</strong>
              <span>{{ exam.total_duration_minutes || 'Tidak ditentukan' }} menit</span>
            </div>
            
            <div class="detail-item">
              <strong>👥 Peserta:</strong>
              <span>{{ exam.participant_count || 0 }} orang</span>
            </div>

            <div class="detail-item">
              <strong>🔄 Kesempatan:</strong>
              <span>{{ exam.max_attempts || 'Tidak Terbatas' }}</span>
            </div>
          </div>
        </div>
        
        <div class="exam-actions">
          <button 
            v-if="canJoinExam(exam)"
            @click="joinExam(exam)"
            class="btn btn-primary"
            :disabled="joining"
          >
            {{ joining ? 'Bergabung...' : 'Bergabung' }}
          </button>
          
          <button 
            v-else-if="isParticipating(exam)"
            @click="goToExam(exam)"
            class="btn btn-success"
          >
            Masuk Ujian
          </button>
          
          <span v-else class="exam-disabled">
            {{ getDisabledReason(exam) }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { examsService } from '../services/api'
import { useAdminNotifications } from '../utils/adminNotifications'

const { notify } = useAdminNotifications()

const router = useRouter()
const userStore = useUserStore()

const loading = ref(true)
const joining = ref(false)
const exams = ref([])
const selectedStatus = ref('semua')

// Computed property untuk filter exams berdasarkan status
const filteredExams = computed(() => {
  if (selectedStatus.value === 'semua') {
    return exams.value.sort((a, b) => new Date(b.start_time) - new Date(a.start_time))
  }
  
  return exams.value.filter(exam => {
    const now = new Date()
    const startTime = new Date(exam.start_time)
    const endTime = new Date(exam.end_time)
    
    if (selectedStatus.value === 'akan-datang') {
      return now < startTime
    } else if (selectedStatus.value === 'sedang-berlangsung') {
      return now >= startTime && now <= endTime
    } else if (selectedStatus.value === 'selesai') {
      return now > endTime
    }
    return true
  }).sort((a, b) => new Date(b.start_time) - new Date(a.start_time))
})

const getStatusCount = (status) => {
  if (status === 'semua') return exams.value.length
  
  let count = 0
  const now = new Date()
  
  exams.value.forEach(exam => {
    const startTime = new Date(exam.start_time)
    const endTime = new Date(exam.end_time)
    
    if (status === 'akan-datang' && now < startTime) count++
    else if (status === 'sedang-berlangsung' && now >= startTime && now <= endTime) count++
    else if (status === 'selesai' && now > endTime) count++
  })
  
  return count
}

const getStatusLabel = (status) => {
  const labels = {
    'semua': 'Semua Ujian',
    'akan-datang': '📅 Akan Datang',
    'sedang-berlangsung': '⚡ Sedang Berlangsung',
    'selesai': '✅ Selesai'
  }
  return labels[status] || status
}

onMounted(async () => {
  console.log('🚀 StudentExams mounted')
  console.log('👤 Current user:', userStore.user)
  console.log('🔑 Has token:', !!userStore.token)
  console.log('📍 Is student:', userStore.isStudent)
  
  // Pastikan user sudah login dan merupakan student
  if (!userStore.isAuthenticated) {
    console.log('❌ User not authenticated, redirecting to login')
    router.push('/login')
    return
  }
  
  await loadExams()
})

const loadExams = async () => {
  loading.value = true
  try {
    // Untuk siswa, kita gunakan getActiveExams atau getExams
    // Coba keduanya untuk debugging
    console.log('Loading exams for student...')
    
    let result = await examsService.getActiveExams()
    
    // Jika tidak ada active exams, coba load semua exams
    if (!result.success || (!result.data || (Array.isArray(result.data) && result.data.length === 0))) {
      console.log('No active exams found, trying all exams...')
      result = await examsService.getExams()
    }
    
    if (result.success) {
      const data = result.data
      exams.value = Array.isArray(data) ? data : (data?.results || [])
      console.log('✅ Loaded exams successfully:', exams.value)
      console.log('📊 Exams count:', exams.value.length)
      if (exams.value.length > 0) {
        console.log('🔍 First exam sample:', exams.value[0])
      }
    } else {
      console.error('❌ Error loading exams:', result.error)
      notify({
        type: 'error',
        title: 'Gagal memuat ujian',
        message: 'Gagal memuat daftar ujian: ' + result.error
      })
    }
  } catch (error) {
    console.error('💥 Exception loading exams:', error)
    console.error('🔗 API Base URL:', import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/')
    console.error('👤 Current User:', userStore.user)
    console.error('🔑 Has Token:', !!userStore.token)
    notify({
      type: 'error',
      title: 'Gagal memuat ujian',
      message: 'Terjadi kesalahan saat memuat ujian. Cek console untuk detail.'
    })
  } finally {
    loading.value = false
  }
}

const getSubtestNames = (exam) => {
  if (!exam.subtests || !Array.isArray(exam.subtests)) {
    return 'Tidak ada subtes'
  }
  return exam.subtests.map(s => s.name).join(', ')
}

const formatDateTime = (dateString) => {
  return new Date(dateString).toLocaleString('id-ID', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getStatusClass = (exam) => {
  const now = new Date()
  const startTime = new Date(exam.start_time)
  const endTime = new Date(exam.end_time)
  
  if (exam.status === 'active' && now >= startTime && now <= endTime) {
    return 'status-active'
  } else if (exam.status === 'scheduled' && now < startTime) {
    return 'status-upcoming'
  } else if (exam.status === 'completed' || now > endTime) {
    return 'status-completed'
  } else {
    return 'status-draft'
  }
}

const getStatusText = (exam) => {
  const now = new Date()
  const startTime = new Date(exam.start_time)
  const endTime = new Date(exam.end_time)
  
  // Jika waktu belum dimulai
  if (now < startTime) {
    return 'Akan Datang'
  }
  // Jika waktu sudah lewat
  else if (now > endTime) {
    return 'Selesai'
  }
  // Jika dalam rentang waktu
  else if (now >= startTime && now <= endTime) {
    return 'Sedang Berlangsung'
  }
  // Default berdasarkan status
  else {
    switch(exam.status) {
      case 'active': return 'Aktif'
      case 'scheduled': return 'Terjadwal'
      case 'completed': return 'Selesai'
      case 'draft': return 'Draft'
      default: return exam.status || 'Tidak Diketahui'
    }
  }
}

const canJoinExam = (exam) => {
  const now = new Date()
  const startTime = new Date(exam.start_time)
  const endTime = new Date(exam.end_time)
  
  // Siswa bisa join jika:
  // 1. Dalam rentang waktu ujian
  // 2. Belum berpartisipasi
  const inTimeRange = now >= startTime && now <= endTime
  const alreadyParticipating = isParticipating(exam)
  
  return inTimeRange && !alreadyParticipating
}

const isParticipating = (exam) => {
  // Check if current user is in participant_ids (API baru mengembalikan array ids)
  if (exam.participant_ids && Array.isArray(exam.participant_ids)) {
    return exam.participant_ids.includes(userStore.user?.id)
  }
  // Fallback untuk struktur lama
  if (exam.participants && Array.isArray(exam.participants)) {
    return exam.participants.some(p => p.id === userStore.user?.id)
  }
  return false
}

const getDisabledReason = (exam) => {
  const now = new Date()
  const startTime = new Date(exam.start_time)
  const endTime = new Date(exam.end_time)
  
  if (exam.status === 'draft') {
    return 'Ujian belum diaktifkan'
  } else if (now < startTime) {
    return 'Ujian belum dimulai'
  } else if (now > endTime) {
    return 'Ujian sudah selesai'
  } else if (isParticipating(exam)) {
    return 'Anda sudah bergabung'
  } else {
    return 'Tidak dapat bergabung'
  }
}

/**
 * Join exam: Just register as participant without consuming attempt
 * This allows students to join, see the exam info, but not consume attempts
 */
const joinExam = async (exam) => {
  joining.value = true
  try {
    // Call joinExam API to register student as participant (no attempt consumed)
    const result = await examsService.joinExam(exam.id)
    if (result.success) {
      notify({
        type: 'success',
        title: 'Berhasil bergabung',
        message: 'Berhasil bergabung ke ujian! Klik "Masuk Ujian" untuk mulai mengerjakan.'
      })
      await loadExams() // Refresh list to show updated participation status
    } else {
      notify({
        type: 'error',
        title: 'Gagal bergabung',
        message: result.error || 'Gagal bergabung ke ujian'
      })
    }
  } catch (error) {
    console.error('Error joining exam:', error)
    notify({
      type: 'error',
      title: 'Gagal bergabung',
      message: 'Gagal bergabung ke ujian'
    })
  } finally {
    joining.value = false
  }
}

/**
 * Enter exam: Navigate to exam detail page
 * The startExam call (and attempt consumption) happens on the exam detail page
 */
const goToExam = (exam) => {
  router.push(`/exam/${exam.id}`)
}
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 1rem;
}

.header-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

h1 {
  margin: 0;
  color: #333;
}

.filter-section {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 2rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.filter-group label {
  font-weight: 600;
  color: #333;
  margin: 0;
}

.filter-buttons {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.filter-btn {
  padding: 0.5rem 1rem;
  border: 2px solid #e0e0e0;
  background: white;
  border-radius: 20px;
  cursor: pointer;
  font-size: 0.95rem;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.filter-btn:hover {
  border-color: #2563eb;
  color: #2563eb;
}

.filter-btn.active {
  background: #2563eb;
  color: white;
  border-color: #2563eb;
}

.count {
  font-size: 0.85rem;
  opacity: 0.8;
}

.alert {
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.alert-info {
  background-color: #d1ecf1;
  color: #0c5460;
  border: 1px solid #bee5eb;
}

.alert-warning {
  background-color: #fff3cd;
  color: #856404;
  border: 1px solid #ffeaa7;
}

.exams-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 1.5rem;
}

.exam-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
  display: flex;
  flex-direction: column;
}

.exam-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.exam-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 1.5rem 1.5rem 1rem;
  margin-bottom: 0.5rem;
  gap: 1rem;
}

.exam-header h3 {
  margin: 0;
  color: #333;
  font-size: 1.25rem;
  flex: 1;
}

.exam-status {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.875rem;
  font-weight: 500;
  white-space: nowrap;
}

.status-active {
  background-color: #d4edda;
  color: #155724;
}

.status-upcoming {
  background-color: #cce5ff;
  color: #004085;
}

.status-completed {
  background-color: #f8d7da;
  color: #721c24;
}

.status-draft {
  background-color: #e2e3e5;
  color: #383d41;
}

.exam-content {
  padding: 0 1.5rem;
  flex: 1;
}

.exam-description {
  color: #666;
  font-size: 0.95rem;
  margin: 0 0 1rem 0;
  line-height: 1.5;
}

.exam-timeline {
  background: #f5f5f5;
  padding: 1rem;
  border-radius: 6px;
  margin-bottom: 1rem;
  font-size: 0.9rem;
}

.timeline-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.timeline-item:last-child {
  margin-bottom: 0;
}

.timeline-label {
  color: #666;
  font-weight: 500;
}

.timeline-value {
  color: #333;
  font-weight: 600;
}

.exam-details {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 0;
  border-bottom: 1px solid #f0f0f0;
  font-size: 0.9rem;
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-item strong {
  color: #333;
}

.detail-item span {
  color: #666;
  font-weight: 500;
}

.exam-actions {
  padding: 1rem 1.5rem;
  border-top: 1px solid #f0f0f0;
  display: flex;
  gap: 1rem;
}

.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 500;
  transition: all 0.2s;
  flex: 1;
}

.btn-primary {
  background-color: #2563eb;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #1d4ed8;
}

.btn-success {
  background-color: #10b981;
  color: white;
}

.btn-success:hover {
  background-color: #059669;
}

.btn-secondary {
  background-color: #6b7280;
  color: white;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #4b5563;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.exam-disabled {
  color: #6b7280;
  font-size: 0.9rem;
  padding: 0.75rem 1.5rem;
  display: block;
  text-align: center;
}
</style>
