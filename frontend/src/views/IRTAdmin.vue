<template>
  <AdminLayout>
    <div class="page-header">
      <div class="header-left">
        <h2>Administrasi Penilaian IRT</h2>
        <p class="subtitle">Kalibrasi parameter, hitung skor, dan analisis ujian</p>
      </div>
    </div>
    
    <div class="irt-tabs">
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'calibration' }"
        @click="activeTab = 'calibration'"
      >
        Kalibrasi Parameter
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'scoring' }"
        @click="activeTab = 'scoring'"
      >
        Perhitungan Skor
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'analysis' }"
        @click="activeTab = 'analysis'"
      >
        Analisis Ujian
      </button>
    </div>

    <!-- Calibration Tab -->
    <div v-if="activeTab === 'calibration'" class="tab-content">
      <div class="card">
        <h3>Kalibrasi Parameter IRT</h3>
        <p>Kalibrasi parameter IRT untuk semua soal aktif berdasarkan data respons siswa.</p>
        
        <div class="workflow-info">
          <h4>📋 Alur Penggunaan:</h4>
          <ol>
            <li><strong>Kalibrasi Parameter</strong> (tab ini) - Dilakukan 1x untuk kalibrasi semua soal</li>
            <li><strong>Perhitungan Skor</strong> - Hitung skor IRT untuk setiap siswa yang selesai ujian</li>
            <li><strong>Analisis Ujian</strong> - Lihat kualitas dan informasi ujian</li>
          </ol>
          <p class="note">💡 Kalibrasi hanya perlu dilakukan sekali saat pertama kali setup atau setelah perubahan signifikan pada soal.</p>
        </div>
        
        <div class="form-group">
          <label>Pilih Soal untuk Kalibrasi</label>
          <select v-model="selectedQuestions" multiple class="form-input" style="height: 200px;">
            <option v-for="question in questions" :key="question.id" :value="question.id">
              {{ question.subject_name }} - {{ question.question_text.substring(0, 50) }}...
            </option>
          </select>
          <small class="text-muted">Kosongkan untuk memilih semua soal aktif</small>
        </div>

        <button 
          @click="calibrateParameters" 
          class="btn btn-primary"
          :disabled="calibrating"
        >
          {{ calibrating ? 'Mengkalibrasi...' : 'Mulai Kalibrasi' }}
        </button>

        <div v-if="calibrationResult" class="mt-3">
          <div class="alert" :class="calibrationResult.success ? 'alert-success' : 'alert-error'">
            <h4>{{ calibrationResult.success ? 'Kalibrasi Berhasil!' : 'Kalibrasi Gagal' }}</h4>
            <p>Total soal: {{ calibrationResult.total_questions }}</p>
            <p>Berhasil: {{ calibrationResult.success_count }}</p>
            <p>Error: {{ calibrationResult.error_count }}</p>
            
            <div v-if="calibrationResult.results && calibrationResult.results.length > 0" class="mt-3">
              <h5>Detail Hasil:</h5>
              <div class="results-table">
                <table>
                  <thead>
                    <tr>
                      <th>ID Soal</th>
                      <th>Status</th>
                      <th>Discrimination</th>
                      <th>Difficulty</th>
                      <th>Guessing</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="result in visibleCalibrationResults" :key="result.question_id">
                      <td>{{ result.question_id }}</td>
                      <td>
                        <span v-if="result.error" class="error">Error</span>
                        <span v-else class="success">Berhasil</span>
                      </td>
                      <td v-if="!result.error">{{ result.result.discrimination?.toFixed(3) }}</td>
                      <td v-if="!result.error">{{ result.result.difficulty?.toFixed(3) }}</td>
                      <td v-if="!result.error">{{ result.result.guessing?.toFixed(3) }}</td>
                      <td v-if="result.error" colspan="3">{{ result.error }}</td>
                    </tr>
                  </tbody>
                </table>
                <div v-if="calibrationResult.results.length > 10" class="results-footer">
                  <p class="text-muted">
                    {{ showAllCalibrationResults ? 'Menampilkan semua hasil kalibrasi' : `Menampilkan 10 dari ${calibrationResult.results.length} hasil` }}
                  </p>
                  <button class="btn btn-secondary" @click="showAllCalibrationResults = !showAllCalibrationResults">
                    {{ showAllCalibrationResults ? 'Tampilkan 10 teratas' : 'Tampilkan semua' }}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Scoring Tab -->
    <div v-if="activeTab === 'scoring'" class="tab-content">
      <div class="card">
        <h3>Perhitungan Skor IRT</h3>
        <p>Hitung ulang skor ujian menggunakan algoritma IRT.</p>
        
        <div class="form-group">
          <label>Pilih Ujian</label>
          <select v-model="selectedExam" class="form-input" @change="loadParticipations">
            <option value="">Pilih Ujian</option>
            <option v-for="exam in exams" :key="exam.id" :value="exam.id">
              {{ exam.name }} - {{ exam.subtest_name }}
            </option>
          </select>
        </div>

        <div v-if="participations.length > 0" class="form-group">
          <label>Pilih Partisipasi <span class="text-danger">*</span></label>
          <div class="info-box">
            <p><strong>Total partisipasi completed:</strong> {{ participations.length }}</p>
          </div>
          <select v-model="selectedParticipation" class="form-input">
            <option value="">-- Pilih Partisipasi --</option>
            <option v-for="participation in participations" :key="participation.id" :value="participation.id">
              {{ participation.student_name }} (ID: {{ participation.id }})
            </option>
          </select>
          <div class="mt-3" v-if="selectedParticipation">
            <button @click="loadSummary" class="btn btn-secondary" :disabled="loadingSummary">
              {{ loadingSummary ? 'Mengambil ringkasan...' : 'Lihat Ringkasan Benar/Salah' }}
            </button>
            <button @click="calculateScore" class="btn btn-primary" style="margin-left: 0.5rem;" :disabled="!selectedParticipation || calculating">
              {{ calculating ? 'Menghitung...' : 'Hitung Skor IRT' }}
            </button>
          </div>
        </div>

        <div class="mt-3">
          <button @click="checkInvalidParams" class="btn btn-secondary" :disabled="loadingInvalidParams">
            {{ loadingInvalidParams ? 'Memeriksa parameter...' : 'Cek Parameter IRT Bermasalah' }}
          </button>
        </div>

        <div v-if="scoringResult" class="mt-3">
          <div class="alert alert-success">
            <h4>Perhitungan Skor Selesai</h4>
            <div class="score-details">
              <div class="score-item">
                <span class="label">Theta (Kemampuan):</span>
                <span class="value">{{ scoringResult.theta?.toFixed(3) }}</span>
              </div>
              <div class="score-item">
                <span class="label">Standard Error:</span>
                <span class="value">{{ scoringResult.theta_se?.toFixed(3) }}</span>
              </div>
              <div class="score-item">
                <span class="label">Skor Terkonversi:</span>
                <span class="value">{{ scoringResult.scaled_score?.toFixed(0) }}</span>
              </div>
              <div class="score-item">
                <span class="label">Persentil:</span>
                <span class="value">{{ scoringResult.percentile?.toFixed(1) }}%</span>
              </div>
              <div class="score-item">
                <span class="label">Jawaban Benar:</span>
                <span class="value">{{ scoringResult.correct_answers }}/{{ scoringResult.total_questions }}</span>
              </div>
              <div class="score-item">
                <span class="label">Akurasi:</span>
                <span class="value">{{ ((scoringResult.correct_answers / scoringResult.total_questions) * 100).toFixed(1) }}%</span>
              </div>
            </div>
            
            <div v-if="scoringResult.irt_info" class="mt-3">
              <h5>Informasi IRT:</h5>
              <div class="score-item">
                <span class="label">Konvergensi:</span>
                <span class="value" :class="scoringResult.irt_info.convergence ? 'success' : 'warning'">
                  {{ scoringResult.irt_info.convergence ? 'Berhasil' : 'Gagal' }}
                </span>
              </div>
              <div class="score-item">
                <span class="label">Iterasi:</span>
                <span class="value">{{ scoringResult.irt_info.iterations }}</span>
              </div>
              <div class="score-item">
                <span class="label">Log Likelihood:</span>
                <span class="value">{{ scoringResult.irt_info.log_likelihood?.toFixed(3) }}</span>
              </div>
            </div>
          </div>
        </div>

        <div v-if="summaryResult && activeTab === 'scoring'" class="mt-3">
          <div class="alert alert-info">
            <h4>Ringkasan Jawaban (Tanpa IRT)</h4>
            <div class="score-details">
              <div class="score-item">
                <span class="label">Total Soal:</span>
                <span class="value">{{ summaryResult.total_questions }}</span>
              </div>
              <div class="score-item">
                <span class="label">Jawaban Benar:</span>
                <span class="value">{{ summaryResult.correct_answers }}</span>
              </div>
              <div class="score-item">
                <span class="label">Jawaban Salah:</span>
                <span class="value">{{ summaryResult.wrong_answers }}</span>
              </div>
              <div class="score-item">
                <span class="label">Tidak Dijawab:</span>
                <span class="value">{{ summaryResult.unanswered }}</span>
              </div>
              <div class="score-item">
                <span class="label">Akurasi:</span>
                <span class="value">{{ summaryResult.accuracy_percentage?.toFixed(1) }}%</span>
              </div>
            </div>
          </div>
        </div>

        <div v-if="invalidParams && activeTab === 'scoring'" class="mt-3">
          <div class="alert" :class="invalidParams.count === 0 ? 'alert-success' : 'alert-error'">
            <h4>Validasi Parameter IRT</h4>
            <p v-if="invalidParams.count === 0">Semua parameter IRT valid.</p>
            <div v-else>
              <p>{{ invalidParams.count }} soal memiliki parameter tidak valid:</p>
              <div class="results-table">
                <table>
                  <thead>
                    <tr>
                      <th>ID Soal</th>
                      <th>Subtest</th>
                      <th>Issues</th>
                      <th>Sumber</th>
                      <th>a</th>
                      <th>b</th>
                      <th>c</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="row in invalidParams.results" :key="row.question_id">
                      <td>{{ row.question_id }}</td>
                      <td>{{ row.subtest }}</td>
                      <td>{{ row.issues.join(', ') }}</td>
                      <td>{{ row.source }}</td>
                      <td>{{ row.discrimination }}</td>
                      <td>{{ row.difficulty }}</td>
                      <td>{{ row.guessing }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Analysis Tab -->
    <div v-if="activeTab === 'analysis'" class="tab-content">
      <div class="card">
        <h3>Analisis Ujian</h3>
        <p>Analisis kualitas ujian menggunakan IRT.</p>
        
        <div class="form-group">
          <label>Pilih Ujian untuk Analisis</label>
          <select v-model="analysisExam" class="form-input" @change="analyzeExam">
            <option value="">Pilih Ujian</option>
            <option v-for="exam in exams" :key="exam.id" :value="exam.id">
              {{ exam.name }} - {{ exam.subtest_name }}
            </option>
          </select>
        </div>

        <div v-if="analysisResult" class="mt-3">
          <div class="alert alert-info">
            <h4>Hasil Analisis Ujian</h4>
            <p><strong>Nama Ujian:</strong> {{ analysisResult.exam_name }}</p>
            <p><strong>Total Item:</strong> {{ analysisResult.total_items }}</p>
            
            <div class="mt-3">
              <h5>Test Information Function</h5>
              <div class="info-chart">
                <div v-for="data in analysisResult.information_data" :key="data.theta" class="info-item">
                  <span class="theta">θ = {{ data.theta.toFixed(1) }}</span>
                  <div class="info-bar">
                    <div 
                      class="info-fill" 
                      :style="{ width: (data.information / Math.max(...analysisResult.information_data.map(d => d.information)) * 100) + '%' }"
                    ></div>
                  </div>
                  <span class="info-value">{{ data.information.toFixed(2) }}</span>
                </div>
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
import api from '../utils/api'
import AdminLayout from '../components/AdminLayout.vue'
import { useAdminNotifications } from '../utils/adminNotifications'

const { notify } = useAdminNotifications()

const activeTab = ref('calibration')

// Calibration
const questions = ref([])
const selectedQuestions = ref([])
const calibrating = ref(false)
const calibrationResult = ref(null)
const showAllCalibrationResults = ref(false)

const visibleCalibrationResults = computed(() => {
  const results = calibrationResult.value?.results || []
  return showAllCalibrationResults.value ? results : results.slice(0, 10)
})

// Scoring
const exams = ref([])
const selectedExam = ref('')
const participations = ref([])
const selectedParticipation = ref('')
const calculating = ref(false)
const scoringResult = ref(null)
const summaryResult = ref(null)
const loadingSummary = ref(false)
const invalidParams = ref(null)
const loadingInvalidParams = ref(false)

// Analysis
const analysisExam = ref('')
const analysisResult = ref(null)

onMounted(async () => {
  await loadQuestions()
  await loadExams()
})

const loadQuestions = async () => {
  try {
    const { data } = await api.get('questions/questions/')
    questions.value = Array.isArray(data) ? data : (data?.results || [])
  } catch (error) {
    console.error('Error loading questions:', error)
  }
}

const loadExams = async () => {
  try {
    const { data } = await api.get('exams/exams/')
    exams.value = Array.isArray(data) ? data : (data?.results || [])
  } catch (error) {
    console.error('Error loading exams:', error)
  }
}

const loadParticipations = async () => {
  if (!selectedExam.value) {
    participations.value = []
    return
  }
  
  try {
    const { data } = await api.get(`exams/participations/?exam=${selectedExam.value}`)
    const items = Array.isArray(data) ? data : (data?.results || [])
    
    // Filter hanya participations yang completed dan punya jawaban
    participations.value = items
      .filter(p => p.status === 'completed') // Hanya completed
      .map(p => {
        // Handle berbagai struktur data student
        let studentName = 'Unknown'
        if (p.student_name) {
          studentName = p.student_name
        } else if (typeof p.student === 'object' && p.student) {
          studentName = p.student.get_full_name || p.student.full_name || p.student.username || 'Unknown'
        } else if (typeof p.student === 'string') {
          studentName = p.student
        }
        
        return {
          ...p,
          student_name: studentName,
          display_name: `${studentName} (${p.status})`
        }
      })
      .sort((a, b) => a.student_name.localeCompare(b.student_name))
    
    if (participations.value.length === 0) {
    notify({
      type: 'info',
      title: 'Belum ada data',
      message: 'Tidak ada partisipasi yang sudah selesai untuk ujian ini. Harap tunggu hingga semua siswa selesai ujian.'
    })
    }
  } catch (error) {
    console.error('Error loading participations:', error)
  notify({
    type: 'error',
    title: 'Gagal memuat partisipasi',
    message: 'Error loading participations: ' + (error.response?.data?.detail || error.message)
  })
    participations.value = []
  }
}

const loadSummary = async () => {
  if (!selectedParticipation.value) {
    notify({
      type: 'warning',
      title: 'Pilih partisipasi',
      message: 'Pilih partisipasi terlebih dahulu'
    })
    return
  }
  loadingSummary.value = true
  summaryResult.value = null
  try {
    const { data } = await api.get(`results/results/${selectedParticipation.value}/summary/`)
    summaryResult.value = data
  } catch (error) {
    console.error('Error loading summary:', error)
    notify({
      type: 'error',
      title: 'Gagal mengambil ringkasan',
      message: 'Error mengambil ringkasan: ' + (error.response?.data?.error || error.message)
    })
  } finally {
    loadingSummary.value = false
  }
}

const checkInvalidParams = async () => {
  loadingInvalidParams.value = true
  invalidParams.value = null
  try {
    const { data } = await api.get('results/irt-parameters/invalid/')
    invalidParams.value = data
  } catch (error) {
    console.error('Error checking params:', error)
    notify({
      type: 'error',
      title: 'Gagal memeriksa parameter',
      message: 'Error memeriksa parameter: ' + (error.response?.data?.error || error.message)
    })
  } finally {
    loadingInvalidParams.value = false
  }
}

const calibrateParameters = async () => {
  calibrating.value = true
  calibrationResult.value = null
  showAllCalibrationResults.value = false
  
  try {
    const { data } = await api.post('results/irt-parameters/calibrate/')
    calibrationResult.value = {
      success: true,
      ...data
    }
  } catch (error) {
    console.error('Error calibrating parameters:', error)
    calibrationResult.value = {
      success: false,
      error: error.response?.data?.error || 'Terjadi kesalahan saat kalibrasi'
    }
  } finally {
    calibrating.value = false
  }
}

const calculateScore = async () => {
  if (!selectedParticipation.value) {
    notify({
      type: 'warning',
      title: 'Pilih partisipasi',
      message: 'Pilih partisipasi terlebih dahulu'
    })
    return
  }
  
  const selected = participations.value.find(p => p.id == selectedParticipation.value)
  if (!selected) {
    notify({
      type: 'error',
      title: 'Data tidak ditemukan',
      message: 'Partisipasi tidak ditemukan'
    })
    return
  }
  
  if (selected.status !== 'completed') {
    notify({
      type: 'warning',
      title: 'Status belum selesai',
      message: 'Hanya partisipasi yang sudah "completed" dapat dihitung skornya'
    })
    return
  }
  
  calculating.value = true
  scoringResult.value = null
  
  try {
    console.log(`Calculating score for participation ${selectedParticipation.value}...`)
    const { data } = await api.post(`results/results/${selectedParticipation.value}/calculate/`)
    console.log('Score calculation result:', data)
    scoringResult.value = data
  } catch (error) {
    console.error('Error calculating score:', error)
    const errorMsg = error.response?.data?.detail || error.response?.data?.error || error.message || 'Terjadi kesalahan saat menghitung skor'
    notify({
      type: 'error',
      title: 'Gagal menghitung skor',
      message: errorMsg
    })
  } finally {
    calculating.value = false
  }
}

const analyzeExam = async () => {
  if (!analysisExam.value) {
    analysisResult.value = null
    return
  }
  
  try {
    // Placeholder untuk analisis ujian
    // Implementasi endpoint analisis ujian akan ditambahkan nanti
    analysisResult.value = {
      exam_name: exams.value.find(e => e.id == analysisExam.value)?.name || 'Unknown',
      total_items: 50,
      information_data: [
        { theta: -3.0, information: 0.5 },
        { theta: -2.5, information: 1.2 },
        { theta: -2.0, information: 2.1 },
        { theta: -1.5, information: 3.5 },
        { theta: -1.0, information: 5.2 },
        { theta: -0.5, information: 7.8 },
        { theta: 0.0, information: 10.5 },
        { theta: 0.5, information: 8.9 },
        { theta: 1.0, information: 6.2 },
        { theta: 1.5, information: 4.1 },
        { theta: 2.0, information: 2.8 },
        { theta: 2.5, information: 1.9 },
        { theta: 3.0, information: 1.2 }
      ]
    }
  } catch (error) {
    console.error('Error analyzing exam:', error)
  }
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

.irt-tabs {
  display: flex;
  gap: 0;
  margin-bottom: 2rem;
  border-bottom: 2px solid #eee;
  background: white;
  border-radius: 12px 12px 0 0;
  overflow: hidden;
}

.tab-btn {
  padding: 0.75rem 1.5rem;
  border: none;
  background: white;
  cursor: pointer;
  border-bottom: 3px solid transparent;
  transition: all 0.3s;
  color: #666;
  font-weight: 500;
}

.tab-btn:hover {
  color: #667eea;
  background: #f8f9fa;
}

.tab-btn.active {
  border-bottom-color: #667eea;
  color: #667eea;
  font-weight: bold;
}

.tab-content {
  margin-top: 1rem;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  border-bottom: 3px solid #eee;
}

.card h3 {
  margin-top: 0;
  margin-bottom: 0.5rem;
  color: #2c3e50;
  font-size: 1.3rem;
}

.card p {
  color: #666;
  margin-top: 0;
  margin-bottom: 1.5rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.75rem;
  font-weight: 500;
  color: #2c3e50;
  font-size: 0.95rem;
}

.form-input, .form-select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  outline: none;
  font-size: 1rem;
  transition: border-color 0.2s;
}

.form-input:focus, .form-select:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s;
  font-size: 0.95rem;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover:not(:disabled) {
  background: #5a6268;
}

.results-table {
  overflow-x: auto;
  margin-top: 1rem;
  border-radius: 6px;
  border: 1px solid #dee2e6;
}

.results-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  margin-top: 0.75rem;
}

.results-table table {
  width: 100%;
  border-collapse: collapse;
}

.results-table th,
.results-table td {
  padding: 0.75rem;
  text-align: left;
  border-bottom: 1px solid #dee2e6;
}

.results-table th {
  background: #f8f9fa;
  font-weight: bold;
  color: #2c3e50;
  font-size: 0.9rem;
}

.results-table td {
  color: #495057;
  font-size: 0.9rem;
}

.score-details {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
  margin-top: 1.5rem;
}

.score-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 6px;
  border: 1px solid #e9ecef;
}

.score-item .label {
  font-weight: 500;
  color: #495057;
  font-size: 0.9rem;
}

.score-item .value {
  font-weight: bold;
  color: #667eea;
  font-size: 1.1rem;
}

.score-item .value.success {
  color: #28a745;
}

.score-item .value.warning {
  color: #ffc107;
}

.info-chart {
  margin-top: 1.5rem;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 0.75rem;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 6px;
}

.theta {
  min-width: 70px;
  font-size: 0.85rem;
  color: #6c757d;
  font-weight: 500;
}

.info-bar {
  flex: 1;
  height: 24px;
  background: #e9ecef;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: inset 0 1px 2px rgba(0,0,0,0.05);
}

.info-fill {
  height: 100%;
  background: linear-gradient(90deg, #28a745, #ffc107, #dc3545);
  transition: width 0.3s ease;
}

.info-value {
  min-width: 70px;
  text-align: right;
  font-size: 0.9rem;
  color: #495057;
  font-weight: 500;
}

.text-muted {
  color: #6c757d;
  font-size: 0.85rem;
}

.alert {
  padding: 1.5rem;
  border-radius: 8px;
  margin-top: 1.5rem;
  border-left: 4px solid;
}

.alert-success {
  background: #d4edda;
  color: #155724;
  border-left-color: #28a745;
}

.alert-error {
  background: #f8d7da;
  color: #721c24;
  border-left-color: #dc3545;
}

.alert-info {
  background: #d1ecf1;
  color: #0c5460;
  border-left-color: #17a2b8;
}

.alert h4 {
  margin-top: 0;
  margin-bottom: 0.5rem;
  font-size: 1.1rem;
}

.workflow-info {
  background: #e7f3ff;
  border-left: 4px solid #2196F3;
  padding: 1.5rem;
  border-radius: 6px;
  margin-bottom: 2rem;
}

.workflow-info h4 {
  margin-top: 0;
  margin-bottom: 1rem;
  color: #1565c0;
  font-size: 1.05rem;
}

.workflow-info ol {
  margin: 0 0 1rem 0;
  padding-left: 1.5rem;
}

.workflow-info li {
  margin-bottom: 0.75rem;
  color: #2c3e50;
  line-height: 1.6;
}

.workflow-info .note {
  background: white;
  padding: 1rem;
  border-radius: 4px;
  margin: 0;
  color: #2c3e50;
  font-size: 0.95rem;
}

.info-box {
  background: #f0f4ff;
  border: 1px solid #cce0ff;
  padding: 1rem;
  border-radius: 6px;
  margin-bottom: 1rem;
}

.info-box p {
  margin: 0;
  color: #2c3e50;
  font-size: 0.95rem;
}

.text-danger {
  color: #e74c3c;
}

.mt-3 { margin-top: 1.5rem; }
</style>
