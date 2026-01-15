<template>
  <div class="results-page">
    <div class="page-header">
      <div class="header-left">
        <h2>Hasil Ujian Saya</h2>
        <p class="subtitle">Lihat perkembangan dan analisis hasil ujian Anda</p>
      </div>
      <div class="header-actions">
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
      </div>
    </div>
    
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>Memuat hasil ujian...</p>
    </div>
    
    <div v-else-if="filteredResults.length === 0" class="empty-state">
      <div class="empty-icon">📊</div>
      <h3>Belum Ada Hasil Ujian</h3>
      <p>Anda belum mengikuti ujian apapun atau hasil belum tersedia</p>
      <router-link to="/student-exams" class="btn btn-primary">Lihat Ujian Tersedia</router-link>
    </div>
    
    <div v-else class="results-content">
      <!-- Summary Stats -->
      <div class="stats-row">
        <div class="stat-box">
          <div class="stat-icon">🎯</div>
          <span class="stat-value">{{ filteredResults.length }}</span>
          <p class="stat-label">Total Ujian</p>
        </div>
        
        <div class="stat-box">
          <div class="stat-icon">⭐</div>
          <span class="stat-value">{{ averageScore.toFixed(0) }}</span>
          <p class="stat-label">Skor Rata-rata</p>
        </div>
        
        <div class="stat-box">
          <div class="stat-icon">📈</div>
          <span class="stat-value">{{ averageAccuracy.toFixed(1) }}%</span>
          <p class="stat-label">Akurasi Rata-rata</p>
        </div>
        
        <div class="stat-box">
          <div class="stat-icon">🏆</div>
          <span class="stat-value">{{ bestRank }}</span>
          <p class="stat-label">Peringkat Terbaik</p>
        </div>
      </div>
      
      <!-- Results List -->
      <div class="results-section">
        <div v-for="result in filteredResults" :key="result.id" class="result-card">
          <div class="result-header">
            <div class="result-title">
              <h3>{{ result.exam.name || result.exam_name }}</h3>
              <span class="result-date">{{ formatDate(result.completed_at || result.calculated_at) }}</span>
            </div>
            <div class="result-score" :class="getScoreClass(result.scaled_score)">
              {{ formatIRTScore(result.scaled_score) }}
              <!-- <span v-if="isPendingIRT(result.scaled_score)" class="badge pending">Menunggu IRT</span> -->
            </div>
          </div>
          
          <div class="result-details">
            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">Jawaban Benar</span>
                <span class="detail-value">{{ result.correct_answers || 0 }}/{{ result.total_questions || 0 }}</span>
              </div>
              
              <div class="detail-item">
                <span class="detail-label">Akurasi</span>
                <span class="detail-value">{{ (result.accuracy_percentage || 0).toFixed(1) }}%</span>
              </div>
              
              <div class="detail-item">
                <span class="detail-label">Waktu Pengerjaan</span>
                <span class="detail-value">{{ formatDuration(result.total_time_seconds) }}</span>
              </div>
              
              <div class="detail-item">
                <span class="detail-label">Peringkat</span>
                <span class="detail-value rank">#{{ result.rank || '-' }}</span>
              </div>
            </div>
            
            <!-- Subject breakdown if available -->
            <div v-if="result.subject_results?.length" class="subject-breakdown">
              <h4>Analisis per Mata Pelajaran:</h4>
              <div class="subjects-grid">
                <div v-for="subject in result.subject_results" :key="subject.id" class="subject-item">
                  <div class="subject-name">{{ subject.subject_name }}</div>
                  <div class="subject-score">{{ subject.score?.toFixed(1) || 0 }}</div>
                  <div class="subject-stats">
                    {{ subject.correct_answers || 0 }}/{{ subject.total_questions || 0 }} 
                    ({{ ((subject.correct_answers || 0) / (subject.total_questions || 1) * 100).toFixed(1) }}%)
                  </div>
                </div>
              </div>
            </div>
            
            <div class="result-actions">
              <button @click="viewDetailedResult(result)" class="btn btn-primary btn-sm">
                Lihat Detail
              </button>
              <button @click="viewRanking(result.exam.id)" class="btn btn-secondary btn-sm">
                Lihat Ranking
              </button>
            </div>
          </div>
        </div>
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
            <h4>{{ selectedResult.exam.name }}</h4>
            <div class="detailed-stats">
              <!-- Detailed analysis will go here -->
              <p>Analisis detail sedang dikembangkan...</p>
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
            <div v-for="(rank, index) in ranking" :key="rank.id" class="ranking-item" :class="{ 'current-user': rank.user_id === currentUserId }">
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
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { resultsService } from '../services/api'
import { useUserStore } from '../stores/user'
import { useAdminNotifications } from '../utils/adminNotifications'

const userStore = useUserStore()
const { notify } = useAdminNotifications()

const loading = ref(true)
const loadingRanking = ref(false)
const results = ref([])
const ranking = ref([])
const selectedExam = ref('')
const showDetailModal = ref(false)
const showRankingModal = ref(false)
const selectedResult = ref(null)

const currentUserId = computed(() => userStore.user?.id)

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

const filteredResults = computed(() => {
  if (!selectedExam.value) return results.value
  return results.value.filter(result => {
    const examId = result.exam?.id || result.exam_id
    return examId == selectedExam.value
  })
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

const bestRank = computed(() => {
  if (filteredResults.value.length === 0) return '-'
  const ranks = filteredResults.value.map(result => result.rank || 999).filter(rank => rank !== 999)
  return ranks.length > 0 ? Math.min(...ranks) : '-'
})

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
      // Map serializer fields to component expectations
      results.value = items.map(r => ({
        ...r,
        exam: {
          id: r.participation?.exam?.id || r.exam_id,
          name: r.exam_name || r.participation?.exam?.name || 'Unknown Exam'
        },
        completed_at: r.calculated_at,
        total_time_seconds: 0,
        rank: r.rank || '-',
        subject_results: r.subtest_results || []
      }))
    } else {
      console.error('Error loading results:', result.error)
      notify({
        type: 'error',
        title: 'Gagal memuat hasil',
        message: result.error || 'Gagal memuat hasil ujian'
      })
    }
  } catch (error) {
    console.error('Error loading results:', error)
    notify({
      type: 'error',
      title: 'Gagal memuat hasil',
      message: 'Terjadi kesalahan saat memuat hasil ujian'
    })
  } finally {
    loading.value = false
  }
}

const filterResults = () => {
  // Results will be filtered automatically by computed property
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

// const isPendingIRT = (score) => score === null || score === undefined || score === 0

const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleDateString('id-ID', {
    year: 'numeric',
    month: 'long',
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
      // Map serializer fields to component expectations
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

const closeModal = () => {
  showDetailModal.value = false
  showRankingModal.value = false
  selectedResult.value = null
  ranking.value = []
}
</script>

<style scoped>
.results-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
  background: #f8f9fa;
  min-height: 100vh;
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
  min-width: 250px;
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
  margin-bottom: 2rem;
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
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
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

.results-section {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  padding: 1.5rem;
}

.result-card {
  padding: 1.5rem;
  border: 1px solid #eee;
  border-radius: 8px;
  margin-bottom: 1rem;
  transition: box-shadow 0.2s;
}

.result-card:last-child {
  margin-bottom: 0;
}

.result-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #eee;
}

.result-title h3 {
  margin: 0 0 0.25rem 0;
  color: #2c3e50;
  font-size: 1.2rem;
}

.result-date {
  color: #999;
  font-size: 0.85rem;
}

.result-score {
  font-size: 2rem;
  font-weight: 700;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  background: #f8f9fa;
  min-width: 80px;
  text-align: center;
}

.result-score.excellent { color: #27ae60; }
.result-score.good { color: #f39c12; }
.result-score.fair { color: #e67e22; }
.result-score.poor { color: #e74c3c; }
.result-score.pending { color: #999; font-style: italic; }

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

.result-details {
  margin-bottom: 0;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 6px;
}

.detail-label {
  color: #666;
  font-weight: 500;
  font-size: 0.9rem;
}

.detail-value {
  color: #2c3e50;
  font-weight: 600;
}

.detail-value.rank {
  color: #667eea;
}

.subject-breakdown {
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 1px solid #eee;
}

.subject-breakdown h4 {
  color: #2c3e50;
  margin: 0 0 1rem 0;
  font-size: 1rem;
}

.subjects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.subject-item {
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 6px;
  text-align: center;
  border: 1px solid #eee;
}

.subject-name {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
}

.subject-score {
  font-size: 1.5rem;
  font-weight: 700;
  color: #667eea;
  margin-bottom: 0.25rem;
}

.subject-stats {
  font-size: 0.85rem;
  color: #999;
}

.result-actions {
  display: flex;
  gap: 0.5rem;
  justify-content: flex-end;
}

.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-sm:hover {
  background: #764ba2;
  transform: translateY(-1px);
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

.ranking-item.current-user {
  background: #e3f2fd;
  border-color: #667eea;
  font-weight: 600;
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
  .result-header {
    flex-direction: column;
    text-align: center;
    gap: 1rem;
  }
  
  .detail-grid {
    grid-template-columns: 1fr;
  }
  
  .subjects-grid {
    grid-template-columns: 1fr;
  }
  
  .result-actions {
    flex-direction: column;
  }
  
  .btn-sm {
    width: 100%;
  }
}
</style>

