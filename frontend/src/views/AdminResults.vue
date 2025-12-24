<template>
  <AdminLayout>
    <div class="page-header">
      <div class="header-left">
        <h2>Hasil Ujian Semua Siswa</h2>
        <p class="subtitle">Kelola dan analisis hasil ujian dari semua siswa</p>
      </div>
      <div class="header-actions">
        <button 
          class="btn btn-primary" 
          @click="downloadSummary"
          :disabled="downloadingSummary"
        >
          {{ downloadingSummary ? 'Mengunduh...' : 'Unduh Ringkasan PDF' }}
        </button>
        <button class="btn btn-secondary" @click="loadResults">Segarkan</button>
      </div>
    </div>
    
    <div class="filter-section">
      <div class="filter-group">
        <label>Filter Ujian:</label>
        <select v-model="selectedExam" @change="filterResults" class="form-input">
          <option value="">Semua Ujian</option>
          <option v-for="exam in uniqueExams" :key="exam.id" :value="exam.id">
            {{ exam.name }}
          </option>
        </select>
        
        <label>Filter Siswa:</label>
        <input v-model="searchStudent" type="text" class="form-input" placeholder="Cari nama/email siswa...">
      </div>
    </div>
    
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>Memuat hasil ujian...</p>
    </div>
    
    <div v-else-if="filteredResults.length === 0" class="empty-state">
      <div class="empty-icon">📊</div>
      <h3>Belum Ada Hasil Ujian</h3>
      <p>Tidak ada hasil ujian yang sesuai dengan filter</p>
    </div>
    
    <div v-else class="results-content">
      <!-- Summary Stats -->
      <div class="stats-row">
        <div class="stat-box">
          <div class="stat-icon">📝</div>
          <span class="stat-value">{{ filteredResults.length }}</span>
          <p class="stat-label">Total Hasil</p>
        </div>
        
        <div class="stat-box">
          <div class="stat-icon">⭐</div>
          <span class="stat-value">{{ averageScore.toFixed(0) }}</span>
        <div class="stat-box">
          <div class="stat-icon">⏳</div>
          <span class="stat-value">{{ pendingIRT }}</span>
          <p class="stat-label">Menunggu IRT</p>
        </div>
          <p class="stat-label">Skor Rata-rata</p>
        </div>
        
        <div class="stat-box">
          <div class="stat-icon">📈</div>
          <span class="stat-value">{{ averageAccuracy.toFixed(1) }}%</span>
          <p class="stat-label">Akurasi Rata-rata</p>
        </div>
        
        <div class="stat-box">
          <div class="stat-icon">👥</div>
          <span class="stat-value">{{ uniqueStudents.size }}</span>
          <p class="stat-label">Total Siswa</p>
        </div>
      </div>
      
      <!-- Results Table -->
      <div class="results-table-wrapper">
        <table class="results-table">
          <thead>
            <tr>
              <th>Siswa</th>
              <th>Ujian</th>
              <th>Skor IRT</th>
              <th>Akurasi</th>
              <th>Jawaban Benar</th>
              <th>Waktu</th>
              <th>Peringkat</th>
              <th>Tanggal</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="result in filteredResults" :key="result.id" class="result-row">
              <td class="student-name">{{ result.student_name || 'Unknown' }}</td>
              <td>{{ result.exam.name || result.exam_name }}</td>
              <td class="score-cell" :class="getScoreClass(result.scaled_score)">
                {{ formatIRTScore(result.scaled_score) }}
                <span v-if="isPendingIRT(result.scaled_score)" class="badge pending">Menunggu IRT</span>
              </td>
              <td>{{ (result.accuracy_percentage || 0).toFixed(1) }}%</td>
              <td class="text-center">{{ result.correct_answers || 0 }}/{{ result.total_questions || 0 }}</td>
              <td class="text-center">{{ formatDuration(result.total_time_seconds) }}</td>
              <td class="text-center rank">{{ result.rank || '-' }}</td>
              <td class="date-cell">{{ formatDate(result.completed_at || result.calculated_at) }}</td>
              <td class="action-cell">
                <button @click="viewDetailedResult(result)" class="btn-icon" title="Detail">👁️</button>
                <button @click="viewRanking(result.exam.id)" class="btn-icon" title="Ranking">🏆</button>
                <button 
                  @click="downloadPDF(result)" 
                  class="btn-icon btn-download" 
                  title="Unduh PDF"
                  :disabled="downloadingPDF === result.id"
                >
                  {{ downloadingPDF === result.id ? '⏳' : '📄' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    
    <!-- Result Detail Modal -->
    <div v-if="showDetailModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Detail Hasil Ujian</h3>
          <button @click="closeModal" class="close-btn">&times;</button>
        </div>
        <div class="modal-body">
          <div v-if="selectedResult" class="detailed-result">
            <h4>{{ selectedResult.student_name }} - {{ selectedResult.exam.name }}</h4>
            <div class="detailed-stats">
              <div class="stat-item">
                <span class="label">Skor Skala</span>
                <span class="value">{{ selectedResult.scaled_score?.toFixed(0) || 0 }}</span>
              </div>
              <div class="stat-item">
                <span class="label">Akurasi</span>
                <span class="value">{{ (selectedResult.accuracy_percentage || 0).toFixed(1) }}%</span>
              </div>
              <div class="stat-item">
                <span class="label">Jawaban Benar</span>
                <span class="value">{{ selectedResult.correct_answers || 0 }}/{{ selectedResult.total_questions || 0 }}</span>
              </div>
              <div class="stat-item">
                <span class="label">Waktu Pengerjaan</span>
                <span class="value">{{ formatDuration(selectedResult.total_time_seconds) }}</span>
              </div>
              <div class="stat-item">
                <span class="label">Peringkat</span>
                <span class="value">{{ selectedResult.rank || '-' }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Ranking Modal -->
    <div v-if="showRankingModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Ranking Ujian</h3>
          <button @click="closeModal" class="close-btn">&times;</button>
        </div>
        <div class="modal-body">
          <div v-if="loadingRanking" class="loading-state">
            <div class="spinner"></div>
            <p>Memuat ranking...</p>
          </div>
          <div v-else-if="ranking.length === 0" class="empty-state">
            <p>Data ranking tidak tersedia</p>
          </div>
          <div v-else class="ranking-list">
            <div v-for="(rank, index) in ranking" :key="rank.id" class="ranking-item">
              <div class="rank-position">{{ index + 1 }}</div>
              <div class="rank-info">
                <div class="rank-name">{{ rank.user_name }}</div>
                <div class="rank-score">{{ rank.scaled_score?.toFixed(0) || 0 }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { resultsService } from '../services/api'
import AdminLayout from '../components/AdminLayout.vue'

const loading = ref(true)
const loadingRanking = ref(false)
const downloadingPDF = ref(null)
const downloadingSummary = ref(false)
const results = ref([])
const ranking = ref([])
const selectedExam = ref('')
const searchStudent = ref('')
const showDetailModal = ref(false)
const showRankingModal = ref(false)
const selectedResult = ref(null)

const uniqueExams = computed(() => {
  const examMap = new Map()
  results.value.forEach(result => {
    const exam = result.exam || { id: result.exam_id, name: result.exam_name }
    if (exam.id && !examMap.has(exam.id)) {
      examMap.set(exam.id, exam)
    }
  })
  return Array.from(examMap.values())
})

const uniqueStudents = computed(() => {
  const students = new Set()
  filteredResults.value.forEach(result => {
    students.add(result.student_name || result.student_id)
  })
  return students
})

const filteredResults = computed(() => {
  let filtered = results.value
  
  // Filter by exam
  if (selectedExam.value) {
    filtered = filtered.filter(result => {
      const examId = result.exam?.id || result.exam_id
      return examId == selectedExam.value
    })
  }
  
  // Filter by student
  if (searchStudent.value) {
    const search = searchStudent.value.toLowerCase()
    filtered = filtered.filter(result => {
      const name = (result.student_name || '').toLowerCase()
      const email = (result.student_email || '').toLowerCase()
      return name.includes(search) || email.includes(search)
    })
  }
  
  return filtered
})

const averageScore = computed(() => {
  if (filteredResults.value.length === 0) return 0
  const total = filteredResults.value.reduce((sum, result) => sum + (result.scaled_score || 0), 0)
  return total / filteredResults.value.length
})

const averageAccuracy = computed(() => {
  if (filteredResults.value.length === 0) return 0
  const total = filteredResults.value.reduce((sum, result) => sum + (result.accuracy_percentage || 0), 0)
  return total / filteredResults.value.length
})

const pendingIRT = computed(() => filteredResults.value.filter(r => isPendingIRT(r.scaled_score)).length)

onMounted(async () => {
  await loadResults()
})

const loadResults = async () => {
  loading.value = true
  try {
    const result = await resultsService.getResults()
    if (result.success) {
      const data = result.data
      const items = Array.isArray(data) ? data : (data?.results || [])
      results.value = items.map(r => ({
        ...r,
        exam: {
          id: r.participation?.exam?.id || r.exam_id,
          name: r.exam_name || r.participation?.exam?.name || 'Unknown Exam'
        },
        completed_at: r.calculated_at,
        total_time_seconds: 0,
        rank: r.rank || '-'
      }))
    } else {
      console.error('Error loading results:', result.error)
    }
  } catch (error) {
    console.error('Error loading results:', error)
  } finally {
    loading.value = false
  }
}

const filterResults = () => {
  // Results filtered automatically by computed property
}

const getScoreClass = (score) => {
  if (score === null || score === undefined || score === 0) return 'pending'
  if (score >= 80) return 'excellent'
  if (score >= 70) return 'good'
  if (score >= 60) return 'fair'
  return 'poor'
}

const formatIRTScore = (score) => {
  if (score === null || score === undefined || score === 0) return 'Belum dihitung'
  return Number(score).toFixed(0)
}

const isPendingIRT = (score) => score === null || score === undefined || score === 0

const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleDateString('id-ID', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatDuration = (seconds) => {
  if (!seconds) return '-'
  const minutes = Math.floor(seconds / 60)
  const remainingSeconds = seconds % 60
  return `${minutes}m ${remainingSeconds}s`
}

const viewDetailedResult = (result) => {
  selectedResult.value = result
  showDetailModal.value = true
}

const viewRanking = async (examId) => {
  showRankingModal.value = true
  loadingRanking.value = true
  
  try {
    const result = await resultsService.getExamRankings(examId)
    if (result.success) {
      const data = result.data
      const items = Array.isArray(data) ? data : (data?.results || [])
      ranking.value = items.map(r => ({
        ...r,
        user_id: r.student,
        user_name: r.student_name,
        id: r.id
      }))
    } else {
      console.error('Error loading ranking:', result.error)
      ranking.value = []
    }
  } catch (error) {
    console.error('Error loading ranking:', error)
    ranking.value = []
  } finally {
    loadingRanking.value = false
  }
}

const downloadPDF = async (result) => {
  downloadingPDF.value = result.id
  try {
    const response = await resultsService.downloadResultPDF(result.id)
    if (response.success) {
      const blob = new Blob([response.data], { type: 'application/pdf' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      
      // Generate filename
      const studentName = result.student_name || 'Student'
      const examName = result.exam?.name || result.exam_name || 'Exam'
      const filename = `Laporan_Hasil_${studentName.replace(/\s+/g, '_')}_${examName.replace(/\s+/g, '_')}.pdf`
      
      link.download = filename
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } else {
      alert('Gagal mengunduh PDF: ' + response.error)
    }
  } catch (error) {
    console.error('Error downloading PDF:', error)
    alert('Terjadi kesalahan saat mengunduh PDF')
  } finally {
    downloadingPDF.value = null
  }
}

const downloadSummary = async () => {
  if (downloadingSummary.value) return
  downloadingSummary.value = true
  try {
    const examId = selectedExam.value || null
    const response = await resultsService.downloadResultsSummaryPDF(examId)
    if (response.success) {
      const blob = new Blob([response.data], { type: 'application/pdf' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url

      const examName = examId
        ? (uniqueExams.value.find(exam => String(exam.id) === String(examId))?.name || 'Ujian_Terpilih')
        : 'Semua_Ujian'
      const filename = `Ringkasan_Hasil_${examName.replace(/\s+/g, '_')}.pdf`

      link.download = filename
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } else {
      alert('Gagal mengunduh ringkasan PDF: ' + response.error)
    }
  } catch (error) {
    console.error('Error downloading summary PDF:', error)
    alert('Terjadi kesalahan saat mengunduh ringkasan PDF')
  } finally {
    downloadingSummary.value = false
  }
}

const closeModal = () => {
  showDetailModal.value = false
  showRankingModal.value = false
  selectedResult.value = null
  ranking.value = []
}
</script>

<style scoped>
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
  font-size: 0.95rem;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.filter-section {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  margin-bottom: 2rem;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.filter-group label {
  font-weight: 500;
  color: #2c3e50;
  white-space: nowrap;
}

.form-input {
  min-width: 200px;
  padding: 0.6rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  outline: none;
  transition: border-color 0.2s;
}

.form-input:focus {
  border-color: #667eea;
}

.loading-state, .empty-state {
  text-align: center;
  padding: 3rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.empty-state h3 {
  color: #2c3e50;
  margin-bottom: 1rem;
}

.empty-state p {
  color: #666;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.stat-box {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  text-align: center;
}

.stat-icon {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 0.5rem;
  display: block;
}

.stat-label {
  color: #666;
  font-size: 0.9rem;
  margin: 0;
}

.results-table-wrapper {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  overflow-x: auto;
}

.results-table {
  width: 100%;
  border-collapse: collapse;
}

.results-table thead {
  background: #f8f9fa;
  border-bottom: 2px solid #e9ecef;
}

.results-table th {
  padding: 1rem;
  text-align: left;
  font-weight: 600;
  color: #2c3e50;
  font-size: 0.9rem;
}

.results-table tbody tr {
  border-bottom: 1px solid #e9ecef;
  transition: background 0.2s;
}

.results-table tbody tr:hover {
  background: #f8f9fa;
}

.results-table td {
  padding: 1rem;
  font-size: 0.9rem;
}

.student-name {
  font-weight: 600;
  color: #2c3e50;
}

.score-cell {
  font-weight: 700;
  font-size: 1.1rem;
}

.score-cell.excellent { color: #27ae60; }
.score-cell.good { color: #f39c12; }
.score-cell.fair { color: #e67e22; }
.score-cell.poor { color: #e74c3c; }
.score-cell.pending { color: #999; font-style: italic; }

.badge.pending {
  display: inline-block;
  margin-left: 0.5rem;
  padding: 0.2rem 0.5rem;
  background: #f0f0f0;
  color: #666;
  border-radius: 999px;
  font-size: 0.75rem;
  border: 1px solid #ddd;
}

.text-center {
  text-align: center;
}

.rank {
  font-weight: 600;
  color: #667eea;
}

.date-cell {
  color: #999;
  font-size: 0.85rem;
  white-space: nowrap;
}

.action-cell {
  text-align: center;
}

.btn-icon {
  background: none;
  border: none;
  font-size: 1.2rem;
  cursor: pointer;
  padding: 0.25rem;
  transition: transform 0.2s;
  margin: 0 0.25rem;
}

.btn-icon:hover {
  transform: scale(1.2);
}

.btn-download {
  color: #10b981;
}

.btn-download:hover {
  color: #059669;
}

.btn-download:disabled {
  color: #9ca3af;
  cursor: not-allowed;
  transform: none;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 600px;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 10px 40px rgba(0,0,0,0.2);
}

.modal-header {
  padding: 1.5rem;
  border-bottom: 1px solid #e9ecef;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.3rem;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #999;
  transition: color 0.2s;
}

.close-btn:hover {
  color: #2c3e50;
}

.modal-body {
  padding: 1.5rem;
}

.detailed-result h4 {
  margin: 0 0 1.5rem 0;
  color: #2c3e50;
}

.detailed-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.stat-item {
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 6px;
  border: 1px solid #e9ecef;
}

.stat-item .label {
  display: block;
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.stat-item .value {
  display: block;
  font-size: 1.3rem;
  font-weight: 700;
  color: #667eea;
}

.ranking-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.ranking-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 6px;
  border: 1px solid #e9ecef;
}

.rank-position {
  font-size: 1.3rem;
  font-weight: 700;
  color: #667eea;
  width: 40px;
  text-align: center;
}

.rank-info {
  flex: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.rank-name {
  font-weight: 600;
  color: #2c3e50;
}

.rank-score {
  font-weight: 700;
  color: #667eea;
  font-size: 1.1rem;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@media (max-width: 768px) {
  .results-table {
    font-size: 0.85rem;
  }
  
  .results-table th,
  .results-table td {
    padding: 0.75rem 0.5rem;
  }
  
  .filter-group {
    flex-direction: column;
    align-items: stretch;
  }
  
  .form-input {
    min-width: auto;
    width: 100%;
  }
}
</style>
