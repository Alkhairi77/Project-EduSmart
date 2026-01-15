<template>
  <div class="exam-container">
    <div v-if="loading" class="loading-screen">
      <div class="spinner"></div>
      <p>Memuat ujian...</p>
    </div>
    
    <div v-else-if="!exam" class="error-screen">
      <h2>Ujian tidak ditemukan</h2>
      <router-link to="/student-exams" class="btn btn-primary">Kembali ke Daftar Ujian</router-link>
    </div>
    
    <div v-else-if="!started" class="start-screen">
      <div class="exam-info">
        <h1>{{ exam.name }}</h1>
        <p class="exam-description">{{ exam.description }}</p>
        
        <div class="exam-details">
          <div class="detail-row">
            <strong>Subtes:</strong>
            <span>{{ exam.subtests?.map(s => s.name).join(', ') || 'Tidak ada' }}</span>
          </div>
          <div class="detail-row">
            <strong>Durasi:</strong>
            <span>{{ Math.floor(durationSeconds / 60) }} menit</span>
          </div>
          <div class="detail-row">
            <strong>Jumlah Soal:</strong>
            <span>{{ questions.length }} soal</span>
          </div>
          <div class="detail-row">
            <strong>Waktu Ujian:</strong>
            <span>{{ formatDateTime(exam.start_time) }} - {{ formatDateTime(exam.end_time) }}</span>
          </div>
        </div>

        <!-- Subtest selection is managed by admin during exam creation.
             For students, we auto-select the first subtest when multiple exist. -->
        
        <div class="instructions">
          <h3>Petunjuk Ujian:</h3>
          <ul>
            <li>Pastikan koneksi internet stabil</li>
            <li>Jangan menutup browser atau tab ini selama ujian</li>
            <li>Pilih jawaban dengan mengklik salah satu opsi</li>
            <li>Gunakan tombol navigasi untuk berpindah soal</li>
            <li>Timer akan berjalan otomatis setelah ujian dimulai</li>
            <li>Ujian akan otomatis berakhir jika waktu habis</li>
          </ul>
        </div>
        
        <button class="btn btn-primary btn-lg" @click="startExam" :disabled="starting">
          {{ starting ? 'Memulai...' : 'Mulai Ujian' }}
        </button>
      </div>
    </div>
    
    <div v-else class="exam-interface">
      <!-- Header dengan timer dan informasi -->
      <div class="exam-header">
        <div class="exam-title">
          <h2>{{ exam.name }}</h2>
          <div class="subtest-info" v-if="subtestsList.length > 1">
            Subtes {{ currentSubtestIndex + 1 }}/{{ subtestsList.length }}: <strong>{{ currentSubtest?.name }}</strong>
          </div>
        </div>
        <div class="exam-timer">
          <CountdownTimer :key="currentSubtestIndex" :duration-seconds="durationSeconds" @finish="handleFinish" />
        </div>
      </div>

      <!-- Soal dan jawaban -->
      <div v-if="currentQuestion" class="question-content">
        <div class="question-number">
          Soal {{ currentQuestionIndex + 1 }} dari {{ questions.length }}
        </div>
        
        <div class="question-text">
          {{ currentQuestion.question_text }}
        </div>

        <!-- Gambar-gambar pada Soal (bila ada) -->
        <div v-if="currentQuestion.images && currentQuestion.images.length" class="question-images">
          <div 
            v-for="img in currentQuestion.images"
            :key="img.id || img.image"
            class="q-image"
          >
            <img :src="mediaUrl(img.image)" alt="Gambar soal" />
            <div v-if="img.caption" class="q-caption">{{ img.caption }}</div>
          </div>
        </div>
        
        <div v-if="currentQuestion.choices?.length" class="answer-choices">
          <div 
            v-for="choice in currentQuestion.choices" 
            :key="choice.id"
            @click="selectAnswer(choice.id)"
            :class="['choice-item', {
              'selected': studentAnswers[currentQuestion.id] === choice.id
            }]"
          >
            <div class="choice-label">{{ choiceLabel(choice) }}</div>
            <div class="choice-content">
              <div v-if="choice.image" class="choice-image">
                <img :src="mediaUrl(choice.image)" alt="Gambar jawaban" />
              </div>
              <div class="choice-text">{{ choice.choice_text }}</div>
            </div>
          </div>
        </div>
          <!-- Navigation soal -->
        <div class="question-nav">
          <div class="nav-buttons">
            <button 
              v-for="(q, index) in questions" 
              :key="q.id"
              @click="currentQuestionIndex = index"
              :class="['nav-btn', {
                'active': index === currentQuestionIndex,
                'answered': studentAnswers[q.id]
              }]"
            >
              {{ index + 1 }}
            </button>
          </div>
          <div class="progress-info">
            <span>{{ answeredCount }}/{{ questions.length }} terjawab</span>
          </div>
        </div>
          <!-- Navigation buttons -->
        <div class="exam-controls">
          <button 
            @click="previousQuestion" 
            :disabled="currentQuestionIndex === 0"
            class="btn btn-secondary"
          >
            ← Sebelumnya
          </button>
          
          <button 
            @click="nextQuestion" 
            :disabled="currentQuestionIndex === questions.length - 1 && isLastSubtest"
            class="btn btn-secondary"
          >
            {{ currentQuestionIndex === questions.length - 1 && !isLastSubtest ? 'Subtes Berikutnya →' : 'Selanjutnya →' }}
          </button>
          
          <button 
            @click="confirmSubmit"
            class="btn btn-danger"
            :disabled="submitting"
          >
            {{ isLastSubtest ? (submitting ? 'Mengirim...' : 'Selesai & Kumpulkan') : (submitting ? 'Menyimpan...' : 'Simpan & Lanjut') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { examsService, questionsService, resultsService } from '../services/api'
import api from '../utils/api'
import CountdownTimer from '../components/CountdownTimer.vue'
import { useAdminNotifications } from '../utils/adminNotifications'

const { notify, confirmDialog } = useAdminNotifications()

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const starting = ref(false)
const submitting = ref(false)
const exam = ref(null)
const started = ref(false)
const durationSeconds = ref(90 * 60) // default 90 menit

// Subtest management
const subtestsList = ref([]) // List of subtests in exam order
const currentSubtestIndex = ref(0) // Which subtest is being taken
const selectedSubtestId = ref(null) // Current subtest ID

// Question management
const questions = ref([])
const currentQuestionIndex = ref(0)
const studentAnswers = ref({}) // questionId -> choiceId
const startTime = ref(null)

const currentQuestion = computed(() => {
  return questions.value[currentQuestionIndex.value] || null
})

const answeredCount = computed(() => {
  // Hitung hanya jawaban untuk soal di subtest current
  const currentQuestionIds = questions.value.map(q => q.id)
  return Object.keys(studentAnswers.value).filter(qId => currentQuestionIds.includes(parseInt(qId))).length
})

const currentSubtest = computed(() => {
  return subtestsList.value[currentSubtestIndex.value] || null
})

const isLastSubtest = computed(() => {
  return currentSubtestIndex.value === subtestsList.value.length - 1
})

onMounted(async () => {
  await loadExam()
})

// Helper: build absolute URL for media returned by API (when relative)
const mediaUrl = (path) => {
  if (!path) return ''
  try {
    // If already absolute, return as is
    if (/^https?:\/\//i.test(path)) return path
    const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/'
    const url = new URL(apiBase)
    const origin = `${url.protocol}//${url.host}`
    // Ensure single slash between origin and path
    return path.startsWith('/') ? origin + path : `${origin}/${path}`
  } catch (e) {
    return path
  }
}

// Helper: convert numeric order to letter label (A-E)
const choiceLabel = (choice) => {
  const order = choice?.order
  const map = { 1: 'A', 2: 'B', 3: 'C', 4: 'D', 5: 'E' }
  return choice?.choice_label || map[order] || order || ''
}

const loadExam = async () => {
  loading.value = true
  try {
    const result = await examsService.getExamDetail(route.params.id)
    if (result.success) {
      exam.value = result.data
      
      // Simpan list subtests yang dipilih untuk exam ini
      if (Array.isArray(result.data.subtests) && result.data.subtests.length) {
        subtestsList.value = result.data.subtests
        currentSubtestIndex.value = 0
        
        // Set ke subtest pertama
        await setCurrentSubtest(0)
      }
      
      // Load questions untuk subtest pertama
      await loadQuestionsForCurrentSubtest()
    } else {
      console.error('Error loading exam:', result.error)
    }
  } catch (e) {
    console.error('Error loading exam:', e)
  } finally {
    loading.value = false
  }
}

const setCurrentSubtest = async (subtestIndex) => {
  if (subtestIndex < 0 || subtestIndex >= subtestsList.value.length) {
    return
  }
  
  currentSubtestIndex.value = subtestIndex
  const subtest = subtestsList.value[subtestIndex]
  selectedSubtestId.value = subtest?.id || null
  
  // Set duration untuk subtest ini
  durationSeconds.value = (subtest?.duration_minutes || 90) * 60
  
  // Reset soal dan index soal
  questions.value = []
  currentQuestionIndex.value = 0
  
  // Reset start time untuk timer baru
  startTime.value = new Date()
}

const loadQuestionsForCurrentSubtest = async () => {
  try {
    // Pastikan selectedSubtestId ada sebelum fetch
    if (!selectedSubtestId.value) {
      console.warn('selectedSubtestId tidak diset, tidak bisa load soal')
      questions.value = []
      return
    }
    
    // Ambil soal berdasarkan subtest terpilih
    const result = await questionsService.getQuestions(selectedSubtestId.value)
    if (result.success) {
      const data = result.data
      const items = Array.isArray(data) ? data : (data?.results || [])
      
      // Filter hanya soal aktif dan yang sesuai subtest yang dipilih
      questions.value = items
        .filter(q => {
          // Pastikan soal milik subtest yang dipilih
          const qSubtestId = q.subtest?.id || q.subtest
          return qSubtestId === selectedSubtestId.value
        })
        .filter(q => q.is_active !== false)
      
      currentQuestionIndex.value = 0
      console.log(`Loaded ${questions.value.length} questions for subtest ${selectedSubtestId.value}`)
    }
  } catch (error) {
    console.error('Error loading questions:', error)
    questions.value = []
  }
}

// Subtest changes are not exposed in student UI; duration and questions
// derive from the auto-selected subtest (first or admin-assigned).

const startExam = async () => {
  starting.value = true
  try {
    // Prefer sending selected subtest to backend so participation aligns
    let result = await examsService.startExam(route.params.id, { subtest_id: selectedSubtestId.value })
    // Fallback: if service doesn't accept payload, call API directly
    if (!result?.success) {
      const { data } = await api.post(`exams/exams/${route.params.id}/start/`, {
        subtest_id: selectedSubtestId.value
      })
      result = { success: true, data }
    }
    if (result.success) {
      started.value = true
      startTime.value = new Date()
    } else {
      notify({
        type: 'error',
        title: 'Gagal memulai ujian',
        message: result.error || 'Gagal memulai ujian'
      })
    }
  } catch (e) {
    console.error('Error starting exam:', e)
    notify({
      type: 'error',
      title: 'Gagal memulai ujian',
      message: 'Gagal memulai ujian'
    })
  } finally {
    starting.value = false
  }
}

const selectAnswer = async (choiceId) => {
  const questionId = currentQuestion.value.id
  studentAnswers.value[questionId] = choiceId
  
  // Submit answer immediately
  try {
    const timeSpent = startTime.value ? Math.floor((new Date() - startTime.value) / 1000) : 0
    await resultsService.submitAnswer({
      question_id: questionId,
      selected_choice_id: choiceId,
      time_spent_seconds: timeSpent
    })
  } catch (error) {
    console.error('Error submitting answer:', error)
  }
}

const previousQuestion = () => {
  if (currentQuestionIndex.value > 0) {
    currentQuestionIndex.value--
  }
}

const nextQuestion = () => {
  if (currentQuestionIndex.value < questions.value.length - 1) {
    currentQuestionIndex.value++
  } else if (!isLastSubtest.value) {
    // Soal sudah habis, tapi masih ada subtest berikutnya
    const nextName = subtestsList.value[currentSubtestIndex.value + 1]?.name
    if (!confirmDialog) {
      // Fallback tanpa UI khusus
      if (window.confirm(`Subtes "${currentSubtest.value.name}" sudah selesai. Lanjut ke subtes "${nextName}"?`)) {
        moveToNextSubtest()
      }
      return
    }
    confirmDialog({
      title: 'Lanjut ke subtes berikutnya',
      message: `Subtes "${currentSubtest.value.name}" sudah selesai. Lanjut ke subtes "${nextName}"?`,
      okText: 'Lanjut',
      cancelText: 'Batal'
    }).then(ok => {
      if (ok) moveToNextSubtest()
    })
  }
}

const moveToNextSubtest = async () => {
  if (currentSubtestIndex.value < subtestsList.value.length - 1) {
    // Pindah ke subtest berikutnya
    await setCurrentSubtest(currentSubtestIndex.value + 1)
    await loadQuestionsForCurrentSubtest()
    
    // Log untuk debugging
    console.log(`Pindah ke subtest ${currentSubtestIndex.value + 1}/${subtestsList.value.length}: ${currentSubtest.value?.name}`)
  }
}

const confirmSubmit = () => {
  const unanswered = questions.value.length - answeredCount.value
  if (unanswered > 0) {
    if (!confirmDialog) {
      if (!window.confirm(`Masih ada ${unanswered} soal yang belum dijawab. Yakin ingin melanjutkan?`)) {
        return
      }
    } else {
      confirmDialog({
        title: 'Ada soal belum dijawab',
        message: `Masih ada ${unanswered} soal yang belum dijawab. Yakin ingin melanjutkan?`,
        okText: 'Lanjut',
        cancelText: 'Periksa lagi'
      }).then(ok => {
        if (!ok) return
        if (isLastSubtest.value) {
          submitExam()
        } else {
          moveToNextSubtest()
        }
      })
      return
    }
  }
  
  if (isLastSubtest.value) {
    // Ini subtest terakhir, submit exam
    submitExam()
  } else {
    // Ada subtest berikutnya, lanjut ke subtest berikutnya
    moveToNextSubtest()
  }
}

const submitExam = async () => {
  submitting.value = true
  try {
    console.log('Submitting exam:', route.params.id)
    const result = await examsService.submitExam(route.params.id)
    if (result.success) {
      notify({
        type: 'success',
        title: 'Ujian dikumpulkan',
        message: 'Ujian telah dikumpulkan'
      })
      router.push('/results')
    } else {
      console.error('Submit error:', result.error)
      notify({
        type: 'error',
        title: 'Gagal mengirim ujian',
        message: 'Gagal mengirim ujian: ' + (result.error || 'Unknown error')
      })
    }
  } catch (e) {
    console.error('Error submitting exam:', e)
    const errorMsg = e.response?.data?.message || e.response?.data?.error || e.message || 'Unknown error'
    notify({
      type: 'error',
      title: 'Gagal mengirim ujian',
      message: 'Gagal mengirim ujian: ' + errorMsg
    })
  } finally {
    submitting.value = false
  }
}

const handleFinish = async () => {
  if (!isLastSubtest.value) {
    // Timer habis untuk subtest ini, tapi ada subtest berikutnya
    notify({
      type: 'warning',
      title: 'Waktu subtes habis',
      message: `Waktu untuk subtes "${currentSubtest.value.name}" telah habis! Lanjut ke subtes berikutnya.`
    })
    await moveToNextSubtest()
  } else {
    // Timer habis dan ini subtest terakhir
    notify({
      type: 'warning',
      title: 'Waktu ujian habis',
      message: 'Waktu ujian telah habis!'
    })
    await submitExam()
  }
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
</script>

<style scoped>
.exam-container {
  min-height: 100vh;
  background: #f8f9fa;
}

.loading-screen, .error-screen {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 50vh;
  text-align: center;
}

.start-screen {
  max-width: 800px;
  margin: 2rem auto;
  padding: 2rem;
}

.exam-info {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.exam-info h1 {
  color: #2c3e50;
  margin-bottom: 1rem;
}

.exam-description {
  color: #666;
  margin-bottom: 2rem;
  font-size: 1.1rem;
  line-height: 1.6;
}

.exam-details {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 2rem;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.75rem;
}

.detail-row:last-child {
  margin-bottom: 0;
}

.detail-row strong {
  color: #2c3e50;
}

.instructions {
  margin-bottom: 2rem;
}

.instructions h3 {
  color: #2c3e50;
  margin-bottom: 1rem;
}

.instructions ul {
  text-align: left;
  color: #555;
  line-height: 1.6;
}

.instructions li {
  margin-bottom: 0.5rem;
}

.btn-lg {
  padding: 1rem 2rem;
  font-size: 1.2rem;
  font-weight: 600;
}

/* Exam Interface */
.exam-interface {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.exam-header {
  background: white;
  padding: 1rem 2rem;
  border-bottom: 1px solid #e9ecef;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.exam-header h2 {
  margin: 0;
  color: #2c3e50;
}

.subtest-info {
  font-size: 0.9rem;
  color: #666;
  margin-top: 0.5rem;
}

.question-nav {
  background: white;
  padding: 1rem 2rem;
  border-bottom: 1px solid #e9ecef;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.nav-btn {
  width: 40px;
  height: 40px;
  border: 2px solid #ddd;
  background: white;
  border-radius: 50%;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.nav-btn:hover {
  border-color: #3498db;
}

.nav-btn.active {
  background: #3498db;
  color: white;
  border-color: #3498db;
}

.nav-btn.answered {
  background: #27ae60;
  color: white;
  border-color: #27ae60;
}

.progress-info {
  font-weight: 600;
  color: #2c3e50;
}

.question-content {
  flex: 1;
  padding: 2rem;
  background: white;
  margin: 1rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  overflow-y: auto;
}

.question-number {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 1rem;
  font-weight: 600;
}

.question-text {
  font-size: 1.1rem;
  line-height: 1.6;
  margin-bottom: 2rem;
  color: #333;
}

/* Question images */
.question-images {
  margin-bottom: 1.5rem;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 12px;
}

.q-image {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.q-image img {
  max-width: 100%;
  max-height: 260px;
  object-fit: contain;
}

.q-caption {
  margin-top: 6px;
  font-size: 0.85rem;
  color: #6b7280;
  text-align: center;
}

.answer-choices {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.choice-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.choice-item:hover {
  border-color: #3498db;
  background: #f8f9fa;
}

.choice-item.selected {
  border-color: #3498db;
  background: #e3f2fd;
}

.choice-label {
  width: 30px;
  height: 30px;
  background: #f1f3f4;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  flex-shrink: 0;
}

.choice-item.selected .choice-label {
  background: #3498db;
  color: white;
}

.choice-text {
  flex: 1;
  line-height: 1.5;
}

/* Choice image + content */
.choice-content {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
}

.choice-image img {
  max-width: 100%;
  max-height: 220px;
  object-fit: contain;
  border-radius: 6px;
  background: #fff;
}

.exam-controls {
  background: white;
  padding: 1rem 2rem;
  border-top: 1px solid #e9ecef;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 -2px 4px rgba(0,0,0,0.1);
}

.exam-controls .btn {
  min-width: 120px;
}

@media (max-width: 768px) {
  .exam-header {
    flex-direction: column;
    gap: 1rem;
  }
  
  .question-nav {
    flex-direction: column;
    gap: 1rem;
  }
  
  .exam-controls {
    flex-direction: column;
    gap: 1rem;
  }
  
  .exam-controls .btn {
    width: 100%;
  }
}
</style>

