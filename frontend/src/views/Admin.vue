<template>
  <div class="container">
    <h1>Dashboard Admin</h1>
    
    <div class="admin-tabs">
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'subtests' }"
        @click="activeTab = 'subtests'"
      >
        Subtest
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'questions' }"
        @click="activeTab = 'questions'"
      >
        Soal
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'import' }"
        @click="activeTab = 'import'"
      >
        Import Excel
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'exams' }"
        @click="activeTab = 'exams'"
      >
        Ujian
      </button>
    </div>

    <!-- Subtests Tab -->
    <div v-if="activeTab === 'subtests'" class="tab-content">
      <div class="card">
        <h3>Subtest</h3>
        <button class="btn btn-primary" @click="showSubtestForm = true">Tambah Subtest</button>
        
        <div v-if="showSubtestForm" class="mt-3">
          <form @submit.prevent="createSubtest">
            <div class="form-group">
              <label>Nama Subtest</label>
              <input v-model="newSubtest.name" class="form-input" required />
            </div>
            <div class="form-group">
              <label>Deskripsi</label>
              <textarea v-model="newSubtest.description" class="form-input"></textarea>
            </div>
            <div class="form-group">
              <label>Durasi (menit)</label>
              <input v-model="newSubtest.duration_minutes" type="number" min="1" class="form-input" required />
            </div>
            <button type="submit" class="btn btn-success" :disabled="creatingSubtest">
              {{ creatingSubtest ? 'Menyimpan...' : 'Simpan' }}
            </button>
            <button type="button" class="btn btn-secondary" @click="showSubtestForm = false">Batal</button>
          </form>
        </div>

        <div class="mt-3">
          <div v-if="loadingSubtests" class="alert alert-info">Memuat...</div>
          <div v-else-if="subtests.length === 0" class="alert alert-warning">Belum ada subtest</div>
          <div v-else class="grid grid-2">
            <div v-for="subtest in subtests" :key="subtest.id" class="card">
              <h4>{{ subtest.name }}</h4>
              <p>{{ subtest.description }}</p>
              <p class="text-muted">Durasi: {{ subtest.duration_minutes }} menit</p>
              <p class="text-muted">Dibuat: {{ new Date(subtest.created_at).toLocaleDateString() }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Questions Tab -->
    <div v-if="activeTab === 'questions'" class="tab-content">
      <div class="card">
        <h3>Soal</h3>
        <div class="form-group">
          <label>Filter Subtest</label>
          <select v-model="selectedSubtestId" @change="loadQuestions" class="form-input">
            <option value="">Semua Subtest</option>
            <option v-for="subtest in subtests" :key="subtest.id" :value="subtest.id">
              {{ subtest.name }}
            </option>
          </select>
        </div>
        
        <div v-if="loadingQuestions" class="alert alert-info">Memuat...</div>
        <div v-else-if="questions.length === 0" class="alert alert-warning">Belum ada soal</div>
        <div v-else>
          <div v-for="question in questions" :key="question.id" class="card">
            <h4>{{ question.subtest_name }}</h4>
            <p>{{ question.question_text }}</p>
            <p class="text-muted">
              Tipe: {{ question.question_type }} | 
              Kesulitan: {{ question.difficulty }} | 
              Aktif: {{ question.is_active ? 'Ya' : 'Tidak' }}
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- Import Excel Tab -->
    <div v-if="activeTab === 'import'" class="tab-content">
      <div class="card">
        <h3>Import Soal dari Excel</h3>
        
        <div class="form-group">
          <label>Subtest</label>
          <select v-model="importForm.subtestId" class="form-input" required>
            <option value="">Pilih Subtest</option>
            <option v-for="subtest in subtests" :key="subtest.id" :value="subtest.id">
              {{ subtest.name }}
            </option>
          </select>
        </div>

        <div class="form-group">
          <label>File Excel</label>
          <input 
            type="file" 
            @change="handleFileSelect" 
            accept=".xlsx,.xls"
            class="form-input"
            required
          />
          <small class="text-muted">Format: .xlsx atau .xls</small>
        </div>

        <div v-if="importForm.file" class="alert alert-info">
          File terpilih: {{ importForm.file.name }}
        </div>

        <button 
          @click="importQuestions" 
          class="btn btn-primary"
          :disabled="!importForm.file || !importForm.subtestId || importing"
        >
          {{ importing ? 'Mengimport...' : 'Import Soal' }}
        </button>

        <div v-if="importResult" class="mt-3">
          <div class="alert" :class="importResult.success ? 'alert-success' : 'alert-error'">
            <h4>{{ importResult.success ? 'Import Berhasil!' : 'Import Gagal' }}</h4>
            <p>Total baris: {{ importResult.total_rows }}</p>
            <p>Berhasil: {{ importResult.success_count }}</p>
            <p>Error: {{ importResult.error_count }}</p>
            <div v-if="importResult.error_log" class="mt-2">
              <strong>Error Details:</strong>
              <pre class="text-small">{{ importResult.error_log }}</pre>
            </div>
          </div>
        </div>

        <div class="mt-4">
          <h4>Format Excel yang Diperlukan</h4>
          <div class="alert alert-info">
            <p>Kolom yang harus ada:</p>
            <ul>
              <li><strong>question_text</strong> - Teks pertanyaan</li>
              <li><strong>question_type</strong> - Tipe soal (multiple_choice/essay)</li>
              <li><strong>difficulty</strong> - Tingkat kesulitan (easy/medium/hard)</li>
              <li><strong>choice_a, choice_b, choice_c, choice_d, choice_e</strong> - Pilihan jawaban (opsional)</li>
              <li><strong>correct_answer</strong> - Jawaban benar (A/B/C/D/E)</li>
              <li><strong>discrimination, difficulty_irt, guessing</strong> - Parameter IRT (opsional)</li>
            </ul>
          </div>
        </div>
      </div>
    </div>

    <!-- Exams Tab -->
    <div v-if="activeTab === 'exams'" class="tab-content">
      <div class="card">
        <h3>Ujian</h3>
        <button class="btn btn-primary" @click="showExamForm = true">Buat Ujian Baru</button>
        
        <div v-if="showExamForm" class="mt-3">
          <form @submit.prevent="createExam">
            <div class="form-group">
              <label>Nama Ujian</label>
              <input v-model="newExam.name" class="form-input" required />
            </div>
            <div class="form-group">
              <label>Deskripsi</label>
              <textarea v-model="newExam.description" class="form-input"></textarea>
            </div>
            <div class="form-group">
              <label>Subtest (bisa pilih lebih dari satu)</label>
              <div class="checkbox-group">
                <label v-for="subtest in subtests" :key="subtest.id" class="checkbox-label">
                  <input 
                    type="checkbox" 
                    :value="subtest.id" 
                    v-model="newExam.subtestIds"
                    class="checkbox-input"
                  />
                  {{ subtest.name }} ({{ subtest.duration_minutes }} menit)
                </label>
              </div>
            </div>
            <div class="form-group">
              <label>Mode Sesi</label>
              <div class="radio-group">
                <label class="radio-label">
                  <input 
                    type="radio" 
                    value="single" 
                    v-model="newExam.sessionMode"
                    class="radio-input"
                  />
                  Satu Sesi (Semua siswa dalam rentang waktu yang sama)
                </label>
                <label class="radio-label">
                  <input 
                    type="radio" 
                    value="multiple" 
                    v-model="newExam.sessionMode"
                    class="radio-input"
                  />
                  Multiple Sesi (Bagi siswa dalam beberapa kelompok)
                </label>
              </div>
            </div>
            
            <div class="form-group">
              <label>Waktu Mulai</label>
              <input v-model="newExam.start_time" type="datetime-local" class="form-input" required />
            </div>
            <div class="form-group">
              <label>Waktu Selesai</label>
              <input v-model="newExam.end_time" type="datetime-local" class="form-input" required />
            </div>
            
            <div v-if="newExam.sessionMode === 'single'" class="form-group">
              <label>Kapasitas Maksimal</label>
              <input v-model="newExam.maxParticipants" type="number" min="1" class="form-input" placeholder="200" />
              <small class="text-muted">Jumlah maksimal siswa yang bisa mengikuti ujian</small>
            </div>
            <div class="form-group">
              <label>Maksimal Percobaan</label>
              <input v-model="newExam.max_attempts" type="number" min="1" class="form-input" required />
            </div>
            <button type="submit" class="btn btn-success" :disabled="creatingExam">
              {{ creatingExam ? 'Menyimpan...' : 'Simpan' }}
            </button>
            <button type="button" class="btn btn-secondary" @click="showExamForm = false">Batal</button>
          </form>
        </div>

        <div class="mt-3">
          <div v-if="loadingExams" class="alert alert-info">Memuat...</div>
          <div v-else-if="exams.length === 0" class="alert alert-warning">Belum ada ujian</div>
          <div v-else>
            <div v-for="exam in exams" :key="exam.id" class="card">
              <h4>{{ exam.name }}</h4>
              <p>{{ exam.description }}</p>
              <p>Subtest: {{ exam.subtests?.map(s => s.name).join(', ') || 'Tidak ada' }}</p>
              <p>Waktu: {{ new Date(exam.start_time).toLocaleString() }} - {{ new Date(exam.end_time).toLocaleString() }}</p>
              <p>Status: {{ exam.status }} | Peserta: {{ exam.participant_count }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { questionsService, examsService } from '../services/api'

const activeTab = ref('subtests')

// Subtests
const subtests = ref([])
const loadingSubtests = ref(false)
const showSubtestForm = ref(false)
const creatingSubtest = ref(false)
const newSubtest = ref({
  name: '',
  description: '',
  duration_minutes: 60
})

// Questions
const questions = ref([])
const loadingQuestions = ref(false)
const selectedSubtestId = ref('')

// Import
const importForm = ref({
  subtestId: '',
  file: null
})
const importing = ref(false)
const importResult = ref(null)

// Exams
const exams = ref([])
const loadingExams = ref(false)
const showExamForm = ref(false)
const creatingExam = ref(false)
const newExam = ref({
  name: '',
  description: '',
  subtestIds: [],
  sessionMode: 'single',
  start_time: '',
  end_time: '',
  maxParticipants: 200,
  max_attempts: 1
})

onMounted(async () => {
  await loadSubtests()
  await loadExams()
})

const loadSubtests = async () => {
  loadingSubtests.value = true
  try {
    const result = await examsService.getSubtests()
    if (result.success) {
      const data = result.data
      subtests.value = Array.isArray(data) ? data : (data?.results || [])
    } else {
      console.error('Error loading subtests:', result.error)
    }
  } catch (error) {
    console.error('Error loading subtests:', error)
  } finally {
    loadingSubtests.value = false
  }
}

const loadQuestions = async () => {
  loadingQuestions.value = true
  try {
    const result = await questionsService.getQuestions(selectedSubtestId.value || null)
    if (result.success) {
      const data = result.data
      questions.value = Array.isArray(data) ? data : (data?.results || [])
    } else {
      console.error('Error loading questions:', result.error)
    }
  } catch (error) {
    console.error('Error loading questions:', error)
  } finally {
    loadingQuestions.value = false
  }
}


const loadExams = async () => {
  loadingExams.value = true
  try {
    const result = await examsService.getExams()
    if (result.success) {
      const data = result.data
      exams.value = Array.isArray(data) ? data : (data?.results || [])
    } else {
      console.error('Error loading exams:', result.error)
    }
  } catch (error) {
    console.error('Error loading exams:', error)
  } finally {
    loadingExams.value = false
  }
}

const createSubtest = async () => {
  creatingSubtest.value = true
  try {
    const result = await examsService.createSubtest(newSubtest.value)
    if (result.success) {
      await loadSubtests()
      newSubtest.value = { name: '', description: '', duration_minutes: 60 }
      showSubtestForm.value = false
      alert('Subtest berhasil dibuat')
    } else {
      console.error('Error creating subtest:', result.error)
      alert('Gagal membuat subtest: ' + result.error)
    }
  } catch (error) {
    console.error('Error creating subtest:', error)
    alert('Gagal membuat subtest')
  } finally {
    creatingSubtest.value = false
  }
}

const createExam = async () => {
  if (newExam.value.subtestIds.length === 0) {
    alert('Pilih minimal satu subtest')
    return
  }
  
  creatingExam.value = true
  try {
    const examData = {
      ...newExam.value,
      subtest_ids: newExam.value.subtestIds,
      start_time: new Date(newExam.value.start_time).toISOString(),
      end_time: new Date(newExam.value.end_time).toISOString()
    }
    
    const result = await examsService.createExam(examData)
    if (result.success) {
      await loadExams()
      newExam.value = {
        name: '',
        description: '',
        subtestIds: [],
        sessionMode: 'single',
        start_time: '',
        end_time: '',
        maxParticipants: 200,
        max_attempts: 1
      }
      showExamForm.value = false
      alert('Ujian berhasil dibuat')
    } else {
      console.error('Error creating exam:', result.error)
      alert('Gagal membuat ujian: ' + result.error)
    }
  } catch (error) {
    console.error('Error creating exam:', error)
    alert('Gagal membuat ujian')
  } finally {
    creatingExam.value = false
  }
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    importForm.value.file = file
  }
}

const importQuestions = async () => {
  if (!importForm.value.file || !importForm.value.subtestId) {
    alert('Pilih file dan subtest terlebih dahulu')
    return
  }

  importing.value = true
  importResult.value = null

  try {
    const result = await questionsService.importQuestionsFromExcel(
      importForm.value.file, 
      importForm.value.subtestId
    )

    if (result.success) {
      importResult.value = result.data.import_log || result.data
      await loadQuestions() // Refresh questions list
    } else {
      importResult.value = {
        success: false,
        error_log: result.error,
        total_rows: 0,
        success_count: 0,
        error_count: 1
      }
    }
  } catch (error) {
    console.error('Error importing questions:', error)
    
    importResult.value = {
      success: false,
      error_log: 'Terjadi kesalahan saat import file',
      total_rows: 0,
      success_count: 0,
      error_count: 1
    }
  } finally {
    importing.value = false
  }
}
</script>

<style scoped>
.admin-tabs {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
  border-bottom: 2px solid #eee;
}

.tab-btn {
  padding: 0.75rem 1.5rem;
  border: none;
  background: none;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.3s;
}

.tab-btn:hover {
  background: #f8f9fa;
}

.tab-btn.active {
  border-bottom-color: #3498db;
  color: #3498db;
  font-weight: bold;
}

.tab-content {
  margin-top: 1rem;
}

.text-muted {
  color: #6c757d;
  font-size: 0.9rem;
}

.text-small {
  font-size: 0.8rem;
}

.mt-2 { margin-top: 0.5rem; }
.mt-3 { margin-top: 1rem; }
.mt-4 { margin-top: 1.5rem; }

.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  max-height: 200px;
  overflow-y: auto;
  border: 1px solid #ddd;
  padding: 1rem;
  border-radius: 4px;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.checkbox-label:hover {
  background-color: #f8f9fa;
}

.checkbox-input {
  margin: 0;
}

.radio-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.radio-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.radio-label:hover {
  background-color: #f8f9fa;
}

.radio-input {
  margin: 0;
}
</style>

