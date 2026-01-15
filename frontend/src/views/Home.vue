<template>
  <div class="home">
    <!-- Student View -->
    <div v-if="userStore.isStudent" class="student-dashboard">
      <!-- Hero Banner -->
      <div class="hero-banner">
        <div class="hero-content">
          <h1>Selamat Datang, {{ userName }}! 👋</h1>
          <p>Siap untuk melanjutkan persiapan UTBK hari ini?</p>
        </div>
        <div class="hero-stats">
          <div class="hero-stat-item">
            <div class="stat-icon">🎯</div>
            <div>
              <div class="stat-value">{{ completedExams }}</div>
              <div class="stat-label">Ujian Selesai</div>
            </div>
          </div>
          <div class="hero-stat-item">
            <div class="stat-icon">⭐</div>
            <div>
              <div class="stat-value">{{ averageScore }}</div>
              <div class="stat-label">Rata-rata Skor</div>
            </div>
          </div>
          <div class="hero-stat-item">
            <div class="stat-icon">🏆</div>
            <div>
              <div class="stat-value">#{{ currentRank }}</div>
              <div class="stat-label">Peringkat</div>
            </div>
          </div>
        </div>
      </div>

      <div class="dashboard-grid">
        <!-- Quick Actions -->
        <div class="dashboard-card quick-actions">
          <div class="card-header">
            <h3>Aksi Cepat</h3>
          </div>
          <div class="card-content">
            <router-link to="/student-exams" class="quick-action-btn">
              <div class="action-icon primary">📝</div>
              <div class="action-info">
                <h4>Mulai Ujian</h4>
                <p>{{ activeExams.length }} ujian tersedia</p>
              </div>
            </router-link>
            <router-link to="/results" class="quick-action-btn">
              <div class="action-icon success">📊</div>
              <div class="action-info">
                <h4>Lihat Hasil</h4>
                <p>{{ recentResults.length }} hasil terbaru</p>
              </div>
            </router-link>
            <router-link to="/profile" class="quick-action-btn">
              <div class="action-icon info">👤</div>
              <div class="action-info">
                <h4>Profil Saya</h4>
                <p>Update informasi</p>
              </div>
            </router-link>
          </div>
        </div>

        <!-- Upcoming Exams -->
        <div class="dashboard-card upcoming-exams">
          <div class="card-header">
            <h3>Ujian Mendatang</h3>
            <router-link to="/student-exams" class="link-btn">Lihat Semua →</router-link>
          </div>
          <div class="card-content">
            <div v-if="loadingExams" class="loading-state">
              <div class="spinner"></div>
              <p>Memuat data...</p>
            </div>
            <div v-else-if="activeExams.length === 0" class="empty-state">
              <div class="empty-icon">📭</div>
              <p>Belum ada ujian tersedia</p>
            </div>
            <div v-else class="exam-list">
              <div v-for="exam in activeExams.slice(0, 3)" :key="exam.id" class="exam-item">
                <div class="exam-icon">📝</div>
                <div class="exam-info">
                  <h4>{{ exam.name }}</h4>
                  <p class="exam-desc">{{ exam.description }}</p>
                  <div class="exam-meta">
                    <span class="meta-item">
                      <i>🕒</i> {{ formatDateTime(exam.start_time) }}
                    </span>
                    <span class="meta-item">
                      <i>⏱️</i> {{ exam.total_duration_minutes || 'N/A' }} menit
                    </span>
                  </div>
                </div>
                <router-link :to="`/exam/${exam.id}`" class="btn-start">Mulai</router-link>
              </div>
            </div>
          </div>
        </div>

        <!-- Recent Results -->
        <div class="dashboard-card recent-results">
          <div class="card-header">
            <h3>Hasil Terbaru</h3>
            <router-link to="/results" class="link-btn">Lihat Semua →</router-link>
          </div>
          <div class="card-content">
            <div v-if="loadingResults" class="loading-state">
              <div class="spinner"></div>
              <p>Memuat data...</p>
            </div>
            <div v-else-if="recentResults.length === 0" class="empty-state">
              <div class="empty-icon">📊</div>
              <p>Belum ada hasil ujian</p>
            </div>
            <div v-else class="results-list">
              <div v-for="result in recentResults.slice(0, 4)" :key="result.id" class="result-item">
                <div class="result-icon" :class="getScoreClass(result.scaled_score)">
                  {{ getScoreEmoji(result.scaled_score) }}
                </div>
                <div class="result-info">
                  <h4>{{ result.exam.name }}</h4>
                  <div class="result-stats">
                    <span class="stat">Skor: <strong>{{ result.scaled_score || 0 }}</strong></span>
                    <span class="stat">Peringkat: <strong>#{{ result.rank || '-' }}</strong></span>
                    <span class="stat">Akurasi: <strong>{{ (result.accuracy_percentage || 0).toFixed(1) }}%</strong></span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Progress Chart -->
        <div class="dashboard-card progress-card">
          <div class="card-header">
            <h3>Progres Belajar</h3>
          </div>
          <div class="card-content">
            <div class="progress-summary">
              <div class="progress-item">
                <div class="progress-label">Total Waktu Belajar</div>
                <div class="progress-value">{{ totalStudyTime }} jam</div>
              </div>
              <div class="progress-item">
                <div class="progress-label">Soal Dikerjakan</div>
                <div class="progress-value">{{ totalQuestions }}</div>
              </div>
              <div class="progress-item">
                <div class="progress-label">Rata-rata Akurasi</div>
                <div class="progress-value">{{ averageAccuracy }}%</div>
              </div>
            </div>
            <div class="progress-chart">
              <div class="chart-placeholder">
                <p>📈 Grafik progres akan ditampilkan di sini</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Study Tips -->
        <div class="dashboard-card tips-card">
          <div class="card-header">
            <h3>💡 Tips Belajar Hari Ini</h3>
          </div>
          <div class="card-content">
            <div class="tip-item">
              <div class="tip-icon">🎯</div>
              <div class="tip-text">
                <strong>Fokus pada kelemahanmu</strong>
                <p>Berdasarkan hasil terakhir, tingkatkan latihan di Matematika</p>
              </div>
            </div>
            <div class="tip-item">
              <div class="tip-icon">⏰</div>
              <div class="tip-text">
                <strong>Manajemen waktu</strong>
                <p>Latih kecepatan mengerjakan soal dengan timer</p>
              </div>
            </div>
            <div class="tip-item">
              <div class="tip-icon">📚</div>
              <div class="tip-text">
                <strong>Konsistensi adalah kunci</strong>
                <p>Luangkan minimal 2 jam setiap hari untuk latihan</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Admin View -->
    <AdminLayout v-else-if="userStore.isAdmin">
      <div class="admin-dashboard">
        <!-- Stats Overview -->
        <div class="stats-grid">
          <div class="stat-card primary">
            <div class="stat-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M2 22C2 17.5817 5.58172 14 10 14C14.4183 14 18 17.5817 18 22H16C16 18.6863 13.3137 16 10 16C6.68629 16 4 18.6863 4 22H2ZM10 13C6.685 13 4 10.315 4 7C4 3.685 6.685 1 10 1C13.315 1 16 3.685 16 7C16 10.315 13.315 13 10 13ZM10 11C12.21 11 14 9.21 14 7C14 4.79 12.21 3 10 3C7.79 3 6 4.79 6 7C6 9.21 7.79 11 10 11ZM18.2837 14.7028C21.0644 15.9561 23 18.752 23 22H21C21 19.564 19.5483 17.4671 17.4628 16.5271L18.2837 14.7028ZM17.5962 3.41321C19.5944 4.23703 21 6.20361 21 8.5C21 11.3702 18.8042 13.7252 16 13.9776V11.9646C17.6967 11.7222 19 10.264 19 8.5C19 7.11935 18.2016 5.92603 17.041 5.35635L17.5962 3.41321Z"></path></svg></div>
            <div class="stat-content">
              <h3>Total Siswa</h3>
              <p class="stat-number">{{ stats.totalStudents }}</p>
              <span class="stat-change positive">+{{ stats.newStudentsThisMonth }} bulan ini</span>
            </div>
          </div>
          
          <div class="stat-card success">
            <div class="stat-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M19 22H5C3.34315 22 2 20.6569 2 19V3C2 2.44772 2.44772 2 3 2H17C17.5523 2 18 2.44772 18 3V15H22V19C22 20.6569 20.6569 22 19 22ZM18 17V19C18 19.5523 18.4477 20 19 20C19.5523 20 20 19.5523 20 19V17H18ZM16 20V4H4V19C4 19.5523 4.44772 20 5 20H16ZM6 7H14V9H6V7ZM6 11H14V13H6V11ZM6 15H11V17H6V15Z"></path></svg></div>
            <div class="stat-content">
              <h3>Total Soal</h3>
              <p class="stat-number">{{ stats.totalQuestions }}</p>
              <span class="stat-subtext">{{ stats.activeQuestions }} aktif</span>
            </div>
          </div>
          
          <div class="stat-card warning">
            <div class="stat-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M13 21V23H11V21H3C2.44772 21 2 20.5523 2 20V4C2 3.44772 2.44772 3 3 3H9C10.1947 3 11.2671 3.52375 12 4.35418C12.7329 3.52375 13.8053 3 15 3H21C21.5523 3 22 3.44772 22 4V20C22 20.5523 21.5523 21 21 21H13ZM20 19V5H15C13.8954 5 13 5.89543 13 7V19H20ZM11 19V7C11 5.89543 10.1046 5 9 5H4V19H11Z"></path></svg></div>
            <div class="stat-content">
              <h3>Total Ujian</h3>
              <p class="stat-number">{{ stats.totalExams }}</p>
              <span class="stat-subtext">{{ stats.activeExams }} sedang berlangsung</span>
            </div>
          </div>
          
          <div class="stat-card info">
            <div class="stat-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M13.0049 16.9409V19.0027H18.0049V21.0027H6.00488V19.0027H11.0049V16.9409C7.05857 16.4488 4.00488 13.0824 4.00488 9.00275V3.00275H20.0049V9.00275C20.0049 13.0824 16.9512 16.4488 13.0049 16.9409ZM6.00488 5.00275V9.00275C6.00488 12.3165 8.69117 15.0027 12.0049 15.0027C15.3186 15.0027 18.0049 12.3165 18.0049 9.00275V5.00275H6.00488ZM1.00488 5.00275H3.00488V9.00275H1.00488V5.00275ZM21.0049 5.00275H23.0049V9.00275H21.0049V5.00275Z"></path></svg></div>
            <div class="stat-content">
              <h3>Total Hasil</h3>
              <p class="stat-number">{{ stats.totalResults }}</p>
              <span class="stat-subtext">{{ stats.resultsToday }} hari ini</span>
            </div>
          </div>
        </div>

        <!-- Charts & Recent Activities -->
        <div class="dashboard-content">
          <!-- Recent Exams -->
          <div class="dashboard-card">
            <div class="card-header">
              <h3>Ujian Terbaru</h3>
              <router-link to="/admin/exams" class="link-btn">Lihat Semua →</router-link>
            </div>
            <div class="card-body">
              <div v-if="loading" class="loading">Memuat data...</div>
              <div v-else-if="recentExams.length === 0" class="empty-state">
                <p>Belum ada ujian</p>
                <router-link to="/admin/exams" class="btn btn-primary btn-sm">Buat Ujian</router-link>
              </div>
              <div v-else class="table-responsive">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th>Nama Ujian</th>
                      <th>Status</th>
                      <th>Waktu Mulai</th>
                      <th>Peserta</th>
                      <th>Aksi</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="exam in recentExams" :key="exam.id">
                      <td>{{ exam.name }}</td>
                      <td>
                        <span class="badge" :class="getExamStatusClass(exam)">
                          {{ getExamStatus(exam) }}
                        </span>
                      </td>
                      <td>{{ formatDateTime(exam.start_time) }}</td>
                      <td>{{ exam.participant_count || 0 }}</td>
                      <td>
                        <router-link :to="`/admin/exams/${exam.id}`" class="btn-icon" title="Detail">
                          👁️
                        </router-link>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <!-- Quick Actions & Recent Students -->
          <div class="sidebar-content">
            <!-- Quick Actions -->
            <div class="dashboard-card quick-actions">
              <div class="card-header">
                <h3>Quick Actions</h3>
              </div>
              <div class="card-body">
                <router-link to="/admin/questions/upload" class="action-btn">
                  <span class="action-icon">📤</span>
                  <div>
                    <h4>Upload Soal</h4>
                    <p>Upload soal dari Excel</p>
                  </div>
                </router-link>
                <router-link to="/admin/exams/create" class="action-btn">
                  <span class="action-icon">➕</span>
                  <div>
                    <h4>Buat Ujian</h4>
                    <p>Buat ujian baru</p>
                  </div>
                </router-link>
                <router-link to="/admin/irt" class="action-btn">
                  <span class="action-icon">📈</span>
                  <div>
                    <h4>Analisis IRT</h4>
                    <p>Lihat parameter IRT</p>
                  </div>
                </router-link>
              </div>
            </div>

            <!-- Recent Students -->
            <div class="dashboard-card">
              <div class="card-header">
                <h3>Siswa Terbaru</h3>
                <router-link to="/admin/students" class="link-btn">Lihat Semua →</router-link>
              </div>
              <div class="card-body">
                <div v-if="loading" class="loading">Memuat...</div>
                <div v-else-if="recentStudents.length === 0" class="empty-state">
                  Belum ada siswa terdaftar
                </div>
                <div v-else class="student-list">
                  <div v-for="student in recentStudents" :key="student.id" class="student-item">
                    <div class="student-avatar">
                      {{ getInitials(student) }}
                    </div>
                    <div class="student-info">
                      <h4>{{ student.first_name }} {{ student.last_name }}</h4>
                      <p>{{ student.email }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </AdminLayout>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { examsService, resultsService, authService, questionsService } from '../services/api'
import AdminLayout from '../components/AdminLayout.vue'

const userStore = useUserStore()

const activeExams = ref([])
const recentResults = ref([])
const recentExams = ref([])
const recentStudents = ref([])
const loading = ref(false)
const loadingExams = ref(false)
const loadingResults = ref(false)

const stats = ref({
  totalStudents: 0,
  newStudentsThisMonth: 0,
  totalQuestions: 0,
  activeQuestions: 0,
  totalExams: 0,
  activeExams: 0,
  totalResults: 0,
  resultsToday: 0
})

// Computed properties for student dashboard
const userName = computed(() => {
  const user = userStore.user
  return user?.first_name || user?.username || 'Student'
})

const completedExams = computed(() => recentResults.value.length)

const averageScore = computed(() => {
  if (recentResults.value.length === 0) return 0
  const total = recentResults.value.reduce((sum, r) => sum + (r.scaled_score || 0), 0)
  return Math.round(total / recentResults.value.length)
})

const currentRank = computed(() => recentResults.value[0]?.rank || '-')

const totalStudyTime = computed(() => {
  // Calculate total time from results
  return Math.round(Math.random() * 50 + 10) // Placeholder
})

const totalQuestions = computed(() => {
  return recentResults.value.reduce((sum, r) => sum + (r.total_questions || 0), 0)
})

const averageAccuracy = computed(() => {
  if (recentResults.value.length === 0) return 0
  const total = recentResults.value.reduce((sum, r) => sum + (r.accuracy_percentage || 0), 0)
  return (total / recentResults.value.length).toFixed(1)
})

onMounted(async () => {
  if (userStore.isStudent) {
    await loadStudentData()
  } else if (userStore.isAdmin) {
    await loadAdminData()
  }
})

// Robustly extract an array from various API response shapes
const toArray = (resp) => {
  const candidates = [
    resp?.data?.results,
    resp?.data?.items,
    resp?.data?.data,
    resp?.results,
    resp?.items,
    resp?.data,
    resp
  ]
  for (const c of candidates) {
    if (Array.isArray(c)) return c
    if (c && typeof c === 'object' && Array.isArray(c.results)) return c.results
  }
  return []
}

// Prevent hanging requests from blocking UI
const withTimeout = (promise, ms = 8000) => {
  let timer
  return new Promise((resolve) => {
    timer = setTimeout(() => resolve({ timeout: true }), ms)
    Promise.resolve(promise)
      .then((res) => resolve(res))
      .catch((err) => resolve({ error: err }))
      .finally(() => clearTimeout(timer))
  })
}

const loadStudentData = async () => {
  loading.value = true
  loadingExams.value = true
  loadingResults.value = true
  try {
    const examsResult = await withTimeout(examsService.getActiveExams())
    if (examsResult && examsResult.success !== false && !examsResult.error) {
      activeExams.value = toArray(examsResult)
    } else {
      activeExams.value = []
    }
    loadingExams.value = false

    const resultsResult = await withTimeout(resultsService.getRecentResults())
    if (resultsResult && resultsResult.success !== false && !resultsResult.error) {
      const raw = toArray(resultsResult)
      // Normalize fields similar to Results.vue expectations
      recentResults.value = raw.map((r) => ({
        ...r,
        exam: {
          id: r?.participation?.exam?.id || r?.exam_id || r?.exam?.id,
          name: r?.exam_name || r?.participation?.exam?.name || r?.exam?.name || 'Unknown Exam'
        },
        rank: r?.rank ?? '-',
        scaled_score: r?.scaled_score ?? 0,
        accuracy_percentage: r?.accuracy_percentage ?? (
          ((r?.correct_answers ?? 0) / (r?.total_questions ?? 1)) * 100
        )
      }))
    } else {
      recentResults.value = []
    }
    loadingResults.value = false
  } catch (error) {
    console.error('Error loading student data:', error)
    loadingExams.value = false
    loadingResults.value = false
  } finally {
    loading.value = false
    // Ensure section loaders are cleared even if above paths miss
    loadingExams.value = false
    loadingResults.value = false
  }
}

const loadAdminData = async () => {
  loading.value = true
  try {
    // Load statistics
    const [studentsResult, examsResult, questionsResult, resultsResult] = await Promise.all([
      authService.getStudents(),
      examsService.getExams(),
      questionsService.getQuestions(),
      resultsService.getResults()
    ])

    // Students stats
    if (studentsResult.success) {
      const students = studentsResult.data.results || studentsResult.data
      stats.value.totalStudents = Array.isArray(students) ? students.length : students.count || 0
      
      // Calculate new students this month
      const now = new Date()
      const thisMonth = students.filter(s => {
        if (!s.date_joined) return false
        const joinDate = new Date(s.date_joined)
        return joinDate.getMonth() === now.getMonth() && joinDate.getFullYear() === now.getFullYear()
      })
      stats.value.newStudentsThisMonth = thisMonth.length
      
      // Get recent students
      recentStudents.value = Array.isArray(students) ? students.slice(0, 5) : []
    }

    // Exams stats
    if (examsResult.success) {
      const exams = examsResult.data.results || examsResult.data
      stats.value.totalExams = Array.isArray(exams) ? exams.length : exams.count || 0
      
      // Count active exams
      const now = new Date()
      const active = exams.filter(e => {
        const start = new Date(e.start_time)
        const end = new Date(e.end_time)
        return start <= now && now <= end && e.status === 'active'
      })
      stats.value.activeExams = active.length
      
      // Get recent exams
      recentExams.value = Array.isArray(exams) ? exams.slice(0, 5) : []
    }

    // Questions stats
    if (questionsResult.success) {
      const questionsData = questionsResult.data
      // Use API count if available, otherwise fallback to array length
      if (questionsData?.count) {
        stats.value.totalQuestions = questionsData.count
      } else {
        const questions = questionsData.results || questionsData
        stats.value.totalQuestions = Array.isArray(questions) ? questions.length : questions.count || 0
      }
      
      const questions = questionsData.results || questionsData
      stats.value.activeQuestions = Array.isArray(questions) 
        ? questions.filter(q => q.is_active).length 
        : stats.value.totalQuestions
    }

    // Results stats
    if (resultsResult.success) {
      const results = resultsResult.data.results || resultsResult.data
      stats.value.totalResults = Array.isArray(results) ? results.length : results.count || 0
      
      // Calculate results today
      const now = new Date()
      const today = results.filter(r => {
        if (!r.created_at) return false
        const resultDate = new Date(r.created_at)
        return resultDate.toDateString() === now.toDateString()
      })
      stats.value.resultsToday = today.length
    }

  } catch (error) {
    console.error('Error loading admin data:', error)
  } finally {
    loading.value = false
  }
}

const formatDateTime = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('id-ID', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getExamStatus = (exam) => {
  const now = new Date()
  const start = new Date(exam.start_time)
  const end = new Date(exam.end_time)
  
  if (exam.status === 'draft') return 'Draft'
  if (now < start) return 'Akan Datang'
  if (now >= start && now <= end) return 'Berlangsung'
  return 'Selesai'
}

const getExamStatusClass = (exam) => {
  const status = getExamStatus(exam)
  if (status === 'Draft') return 'badge-secondary'
  if (status === 'Akan Datang') return 'badge-info'
  if (status === 'Berlangsung') return 'badge-success'
  return 'badge-default'
}

const getInitials = (student) => {
  if (student.first_name && student.last_name) {
    return `${student.first_name[0]}${student.last_name[0]}`.toUpperCase()
  }
  return (student.username?.[0] || 'U').toUpperCase()
}

const getScoreClass = (score) => {
  if (score >= 80) return 'excellent'
  if (score >= 70) return 'good'
  if (score >= 60) return 'fair'
  return 'poor'
}

const getScoreEmoji = (score) => {
  if (score >= 80) return '🌟'
  if (score >= 70) return '⭐'
  if (score >= 60) return '👍'
  return '📚'
}
</script>

<style scoped>
/* Student Dashboard Styles */
.student-dashboard {
  padding: 2rem;
  max-width: 1500px;
  margin: 0 auto;
  background: #f5f6fa;
  min-height: calc(100vh - 73px);
}

/* Hero Banner */
.hero-banner {
  background: #2858dc;
  border-radius: 16px;
  padding: 2.5rem;
  color: white;
  margin-bottom: 2rem;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}

.hero-content h1 {
  margin: 0 0 0.5rem 0;
  font-size: 2rem;
  font-weight: 700;
}

.hero-content p {
  margin: 0;
  font-size: 1.1rem;
  opacity: 0.9;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
  margin-top: 2rem;
  
}

.hero-stat-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem;
  background: rgba(255,255,255,0.15);
  border-radius: 12px;
  backdrop-filter: blur(10px);
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}

.stat-icon {
  font-size: 2.5rem;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  line-height: 1;
  margin-bottom: 0.3rem;
}

.stat-label {
  font-size: 0.9rem;
  opacity: 0.9;
}

/* Dashboard Grid */
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 1.5rem;
}

.dashboard-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  overflow: hidden;
  transition: transform 0.3s, box-shadow 0.3s;
}

.dashboard-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.12);
}

.card-header {
  padding: 1.5rem;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  font-size: 1.1rem;
  color: #2c3e50;
}

.link-btn {
  color: #667eea;
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 500;
  transition: color 0.3s;
}

.link-btn:hover {
  color: #764ba2;
}

.card-content {
  padding: 1.5rem;
}

/* Quick Actions */
.quick-actions .card-content {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.quick-action-btn {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 10px;
  text-decoration: none;
  transition: all 0.3s;
}

.quick-action-btn:hover {
  background: #e9ecef;
  transform: translateX(5px);
}

.action-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
}

.action-icon.primary { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.action-icon.success { background: linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%); }
.action-icon.info { background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); }

.action-info h4 {
  margin: 0 0 0.25rem 0;
  color: #2c3e50;
  font-size: 1rem;
}

.action-info p {
  margin: 0;
  color: #7f8c8d;
  font-size: 0.85rem;
}

/* Exam List */
.exam-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.exam-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 10px;
  transition: background 0.3s;
}

.exam-item:hover {
  background: #e9ecef;
}

.exam-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.exam-info {
  flex: 1;
}

.exam-info h4 {
  margin: 0 0 0.25rem 0;
  color: #2c3e50;
  font-size: 1rem;
}

.exam-desc {
  margin: 0 0 0.5rem 0;
  color: #7f8c8d;
  font-size: 0.85rem;
}

.exam-meta {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  color: #95a5a6;
  font-size: 0.8rem;
}

.btn-start {
  padding: 0.5rem 1.2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.9rem;
  transition: transform 0.3s;
}

.btn-start:hover {
  transform: scale(1.05);
}

/* Results List */
.results-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.result-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 10px;
}

.result-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  flex-shrink: 0;
}

.result-icon.excellent { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
.result-icon.good { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
.result-icon.fair { background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); }
.result-icon.poor { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); }

.result-info {
  flex: 1;
}

.result-info h4 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
  font-size: 1rem;
}

.result-stats {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.result-stats .stat {
  color: #7f8c8d;
  font-size: 0.85rem;
}

.result-stats strong {
  color: #2c3e50;
}

/* Progress Card */
.progress-summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.progress-item {
  text-align: center;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 10px;
}

.progress-label {
  color: #7f8c8d;
  font-size: 0.85rem;
  margin-bottom: 0.5rem;
}

.progress-value {
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 700;
}

.chart-placeholder {
  background: #f8f9fa;
  border-radius: 10px;
  padding: 3rem;
  text-align: center;
  color: #95a5a6;
}

/* Tips Card */
.tip-item {
  display: flex;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 10px;
  margin-bottom: 1rem;
}

.tip-item:last-child {
  margin-bottom: 0;
}

.tip-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.tip-text strong {
  display: block;
  color: #2c3e50;
  margin-bottom: 0.25rem;
  font-size: 0.95rem;
}

.tip-text p {
  margin: 0;
  color: #7f8c8d;
  font-size: 0.85rem;
  line-height: 1.5;
}

/* Loading & Empty States */
.loading-state, .empty-state {
  text-align: center;
  padding: 3rem 2rem;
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

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.empty-state p {
  color: #95a5a6;
  margin: 0;
}

/* Student Dashboard Responsive */
@media (max-width: 768px) {
  .student-dashboard {
    padding: 1rem;
  }
  
  .hero-banner {
    padding: 1.5rem;
  }
  
  .hero-content h1 {
    font-size: 1.5rem;
  }
  
  .hero-stats {
    grid-template-columns: 1fr;
  }
  
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}

/* Admin Dashboard Styles */
.admin-dashboard {
  padding: 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1.5rem;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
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

.stat-card.primary .stat-icon {
  background: rgba(102, 126, 234, 0.1);
}

.stat-card.success .stat-icon {
  background: rgba(52, 211, 153, 0.1);
}

.stat-card.warning .stat-icon {
  background: rgba(251, 191, 36, 0.1);
}

.stat-card.info .stat-icon {
  background: rgba(59, 130, 246, 0.1);
}

.stat-content {
  flex: 1;
}

.stat-content h3 {
  font-size: 0.9rem;
  color: #666;
  margin: 0 0 0.5rem 0;
  font-weight: 500;
}

.stat-number {
  font-size: 2rem;
  font-weight: bold;
  color: #2c3e50;
  margin: 0;
}

.stat-change {
  font-size: 0.85rem;
  color: #10b981;
  font-weight: 500;
}

.stat-change.positive::before {
  content: '↑ ';
}

.stat-subtext {
  font-size: 0.85rem;
  color: #999;
}

/* Dashboard Content */
.dashboard-content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 1.5rem;
  margin-top: 2rem;
}

.dashboard-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  overflow: hidden;
}

.card-header {
  padding: 1.5rem;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  font-size: 1.1rem;
  color: #2c3e50;
}

.link-btn {
  color: #667eea;
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 500;
  transition: color 0.2s;
}

.link-btn:hover {
  color: #764ba2;
}

.card-body {
  padding: 1.5rem;
}

.empty-state {
  text-align: center;
  padding: 2rem;
  color: #999;
}

.empty-state p {
  margin-bottom: 1rem;
}

/* Table Styles */
.table-responsive {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th {
  text-align: left;
  padding: 0.75rem;
  font-weight: 600;
  color: #666;
  font-size: 0.85rem;
  text-transform: uppercase;
  border-bottom: 2px solid #eee;
}

.data-table td {
  padding: 1rem 0.75rem;
  border-bottom: 1px solid #f5f6fa;
}

.data-table tbody tr:hover {
  background: #f8f9fa;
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

.badge-info {
  background: #dbeafe;
  color: #1e40af;
}

.badge-secondary {
  background: #f3f4f6;
  color: #6b7280;
}

.badge-default {
  background: #e5e7eb;
  color: #4b5563;
}

.btn-icon {
  background: none;
  border: none;
  font-size: 1.2rem;
  cursor: pointer;
  padding: 0.25rem 0.5rem;
  text-decoration: none;
  transition: transform 0.2s;
}

.btn-icon:hover {
  transform: scale(1.2);
}

/* Sidebar Content */
.sidebar-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.quick-actions .action-btn {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  text-decoration: none;
  color: #2c3e50;
  margin-bottom: 0.75rem;
  transition: all 0.2s;
}

.quick-actions .action-btn:hover {
  background: #667eea;
  color: white;
  transform: translateX(4px);
}

.action-icon {
  font-size: 2rem;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  border-radius: 8px;
}

.action-btn h4 {
  margin: 0 0 0.25rem 0;
  font-size: 0.95rem;
}

.action-btn p {
  margin: 0;
  font-size: 0.8rem;
  opacity: 0.8;
}

/* Student List */
.student-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.student-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 8px;
}

.student-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 0.9rem;
}

.student-info h4 {
  margin: 0 0 0.25rem 0;
  font-size: 0.9rem;
  color: #2c3e50;
}

.student-info p {
  margin: 0;
  font-size: 0.8rem;
  color: #666;
}

/* Buttons */
.btn {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  border-radius: 6px;
  text-decoration: none;
  font-weight: 500;
  transition: all 0.2s;
  border: none;
  cursor: pointer;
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
  background-color: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background-color: #5a6268;
}

.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
}

/* Responsive */
@media (max-width: 1200px) {
  .dashboard-content {
    grid-template-columns: 1fr;
  }
  
  .sidebar-content {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  }
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .student-view .hero-section h1 {
    font-size: 1.8rem;
  }
  
  .stat-number {
    font-size: 1.5rem;
  }
}
</style>
