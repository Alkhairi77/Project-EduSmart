<template>
  <AdminLayout>
    <div class="questions-page">
      <!-- Header Actions -->
      <div class="page-header">
        <div class="header-left">
          <h2>Manajemen Soal</h2>
          <p class="subtitle">Kelola bank soal untuk ujian UTBK</p>
        </div>
        <div class="header-actions">
          <button @click="showImportModal = true" class="btn btn-primary">
            <span class="btn-icon">📤</span>
            Import Excel
          </button>
          <button @click="showCreateModal = true" class="btn btn-success">
            <span class="btn-icon">➕</span>
            Tambah Soal
          </button>
        </div>
      </div>

      <!-- Filters -->
      <div class="filters-card">
        <div class="filters-grid">
          <div class="filter-item">
            <label>Subtest</label>
            <select v-model="filters.subtestId" @change="loadQuestions" class="form-select">
              <option value="">Semua Subtest</option>
              <option v-for="subtest in subtests" :key="subtest.id" :value="subtest.id">
                {{ subtest.name }}
              </option>
            </select>
          </div>
          
          <div class="filter-item">
            <label>Tipe Soal</label>
            <select v-model="filters.type" @change="loadQuestions" class="form-select">
              <option value="">Semua Tipe</option>
              <option value="multiple_choice">Pilihan Ganda</option>
              <option value="essay">Essay</option>
            </select>
          </div>
          
          <div class="filter-item">
            <label>Kesulitan</label>
            <select v-model="filters.difficulty" @change="loadQuestions" class="form-select">
              <option value="">Semua Tingkat</option>
              <option value="easy">Mudah</option>
              <option value="medium">Sedang</option>
              <option value="hard">Sulit</option>
            </select>
          </div>
          
          <div class="filter-item">
            <label>Status</label>
            <select v-model="filters.isActive" @change="loadQuestions" class="form-select">
              <option value="">Semua Status</option>
              <option value="true">Aktif</option>
              <option value="false">Nonaktif</option>
            </select>
          </div>
        </div>
        
        <div class="search-box">
          <input 
            v-model="searchQuery" 
            @input="debouncedSearch"
            type="text" 
            placeholder="Cari soal berdasarkan teks..." 
            class="search-input"
          />
          <span class="search-icon">🔍</span>
        </div>
      </div>

      <!-- Statistics -->
      <div class="stats-row">
        <div class="stat-box">
          <div class="stat-value">{{ totalQuestions }}</div>
          <div class="stat-label">Total Soal</div>
        </div>
        <div class="stat-box">
          <div class="stat-value">{{ activeQuestions }}</div>
          <div class="stat-label">Aktif</div>
        </div>
        <div class="stat-box">
          <div class="stat-value">{{ questionsByType.multiple_choice || 0 }}</div>
          <div class="stat-label">Pilihan Ganda</div>
        </div>
        <div class="stat-box">
          <div class="stat-value">{{ questionsByType.essay || 0 }}</div>
          <div class="stat-label">Essay</div>
        </div>
      </div>

      <!-- Questions List -->
      <div class="questions-container">
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Memuat soal...</p>
        </div>
        
        <div v-else-if="questions.length === 0" class="empty-state">
          <div class="empty-icon">📝</div>
          <h3>Belum ada soal</h3>
          <p>Mulai dengan mengimport soal dari Excel atau tambah soal manual</p>
          <button @click="showImportModal = true" class="btn btn-primary">
            Import Soal
          </button>
        </div>
        
        <div v-else class="questions-list">
          <div v-for="(question, index) in questions" :key="question.id" class="question-card">
            <div class="question-header">
              <div class="question-number">{{ index + 1 }}</div>
              <div class="question-meta">
                <span class="badge badge-subtest">{{ question.subtest_name }}</span>
                <span class="badge" :class="getDifficultyClass(question.difficulty)">
                  {{ getDifficultyLabel(question.difficulty) }}
                </span>
                <span class="badge" :class="question.is_active ? 'badge-success' : 'badge-secondary'">
                  {{ question.is_active ? 'Aktif' : 'Nonaktif' }}
                </span>
              </div>
              <div class="question-actions">
                <button @click="editQuestion(question)" class="btn-icon" title="Edit">
                  ✏️
                </button>
                <button @click="toggleQuestionStatus(question)" class="btn-icon" :title="question.is_active ? 'Nonaktifkan' : 'Aktifkan'">
                  {{ question.is_active ? '👁️' : '👁️‍🗨️' }}
                </button>
                <button @click="deleteQuestion(question)" class="btn-icon danger" title="Hapus">
                  🗑️
                </button>
              </div>
            </div>
            
            <div class="question-body">
              <div class="question-text" v-html="question.question_text"></div>

              <div v-if="question.images?.length" class="question-images">
                <img 
                  v-for="img in question.images" 
                  :key="img.id" 
                  :src="img.image" 
                  :alt="img.caption || 'Question image'" 
                  class="question-thumb"
                />
              </div>
              
              <div v-if="question.question_type === 'multiple_choice'" class="choices-list">
                <div 
                  v-for="(choice, key) in getChoices(question)" 
                  :key="key"
                  class="choice-item"
                  :class="{ correct: isCorrectAnswer(key, question.correct_answer) }"
                >
                  <span class="choice-label">{{ key.toUpperCase() }}.</span>
                  <div class="choice-content">
                    <span class="choice-text">{{ choice.text }}</span>
                    <img v-if="choice.image" :src="choice.image" alt="Choice image" class="choice-thumb" />
                  </div>
                  <span v-if="isCorrectAnswer(key, question.correct_answer)" class="correct-mark">✓</span>
                </div>
              </div>
            </div>
            
            <div class="question-footer">
              <div class="irt-params">
                <span class="param-item" title="Discrimination">
                  <strong>a:</strong> {{ question.discrimination?.toFixed(2) || 'N/A' }}
                </span>
                <span class="param-item" title="Difficulty">
                  <strong>b:</strong> {{ question.difficulty_irt?.toFixed(2) || 'N/A' }}
                </span>
                <span class="param-item" title="Guessing">
                  <strong>c:</strong> {{ question.guessing?.toFixed(2) || 'N/A' }}
                </span>
              </div>
              <div class="question-timestamp">
                Dibuat: {{ formatDate(question.created_at) }}
              </div>
            </div>
          </div>
        </div>
        
        <!-- Pagination -->
        <div v-if="totalPages > 1" class="pagination">
          <button 
            @click="changePage(currentPage - 1)" 
            :disabled="currentPage === 1"
            class="pagination-btn"
          >
            ← Prev
          </button>
          <span class="pagination-info">
            Halaman {{ currentPage }} dari {{ totalPages }}
          </span>
          <button 
            @click="changePage(currentPage + 1)" 
            :disabled="currentPage === totalPages"
            class="pagination-btn"
          >
            Next →
          </button>
        </div>
      </div>

      <!-- Import Modal -->
      <div v-if="showImportModal" class="modal-overlay" @click="showImportModal = false">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h3>Import Soal dari Excel</h3>
            <button @click="showImportModal = false" class="modal-close">✕</button>
          </div>
          
          <div class="modal-body">
            <div class="form-group">
              <label>Subtest <span class="required">*</span></label>
              <select v-model="importForm.subtestId" class="form-input" required>
                <option value="">Pilih Subtest</option>
                <option v-for="subtest in subtests" :key="subtest.id" :value="subtest.id">
                  {{ subtest.name }}
                </option>
              </select>
            </div>

            <div class="form-group">
              <label>File Excel <span class="required">*</span></label>
              <div class="file-upload">
                <input 
                  type="file" 
                  @change="handleFileSelect" 
                  accept=".xlsx,.xls"
                  id="file-input"
                  class="file-input"
                  required
                />
                <label for="file-input" class="file-label">
                  <span class="file-icon">📁</span>
                  <span>{{ importForm.file ? importForm.file.name : 'Pilih file Excel' }}</span>
                </label>
              </div>
              <small class="help-text">Format: .xlsx atau .xls</small>
              <div class="template-actions">
                <span class="help-text">Gunakan template resmi agar struktur kolom sesuai.</span>
                <button 
                  @click="downloadTemplate" 
                  class="btn btn-secondary"
                  :disabled="downloadingTemplate"
                >
                  {{ downloadingTemplate ? 'Mengunduh...' : 'Unduh Template Excel' }}
                </button>
              </div>
            </div>

            <div v-if="importResult" class="import-result">
              <div class="alert" :class="importResult.success ? 'alert-success' : 'alert-error'">
                <h4>{{ importResult.success ? '✓ Import Berhasil!' : '✗ Import Gagal' }}</h4>
                <div class="result-stats">
                  <div class="result-stat">
                    <span class="result-label">Total Baris:</span>
                    <span class="result-value">{{ importResult.total_rows }}</span>
                  </div>
                  <div class="result-stat">
                    <span class="result-label">Berhasil:</span>
                    <span class="result-value success">{{ importResult.success_count }}</span>
                  </div>
                  <div class="result-stat">
                    <span class="result-label">Error:</span>
                    <span class="result-value error">{{ importResult.error_count }}</span>
                  </div>
                </div>
                <div v-if="importResult.error_log" class="error-log">
                  <strong>Detail Error:</strong>
                  <pre>{{ importResult.error_log }}</pre>
                </div>
              </div>
            </div>

            <div class="format-guide">
              <h4>📋 Format Excel yang Diperlukan</h4>
              <div class="guide-content">
                <p><strong>Kolom wajib:</strong></p>
                <ul>
                  <li><code>question_text</code> - Teks pertanyaan</li>
                  <li><code>question_type</code> - multiple_choice atau essay</li>
                  <li><code>difficulty</code> - easy, medium, atau hard</li>
                  <li><code>correct_answer</code> - A, B, C, D, atau E</li>
                </ul>
                <p><strong>Kolom pilihan ganda (opsional):</strong></p>
                <ul>
                  <li><code>choice_a, choice_b, choice_c, choice_d, choice_e</code></li>
                </ul>
                <p><strong>Parameter IRT (opsional):</strong></p>
                <ul>
                  <li><code>discrimination</code> - Parameter a (0-2)</li>
                  <li><code>difficulty_irt</code> - Parameter b (-3 to 3)</li>
                  <li><code>guessing</code> - Parameter c (0-0.5)</li>
                </ul>
              </div>
            </div>
          </div>
          
          <div class="modal-footer">
            <button @click="showImportModal = false" class="btn btn-secondary">
              Batal
            </button>
            <button 
              @click="importQuestions" 
              class="btn btn-primary"
              :disabled="!importForm.file || !importForm.subtestId || importing"
            >
              {{ importing ? 'Mengimport...' : 'Import Soal' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Create/Edit Modal -->
      <div v-if="showCreateModal" class="modal-overlay" @click="showCreateModal = false">
        <div class="modal-content large" @click.stop>
          <div class="modal-header">
            <h3>{{ editingQuestion ? 'Edit Soal' : 'Tambah Soal Baru' }}</h3>
            <button @click="closeCreateModal" class="modal-close">✕</button>
          </div>
          
          <div class="modal-body">
            <form @submit.prevent="saveQuestion">
              <div class="form-grid">
                <div class="form-group">
                  <label>Subtest <span class="required">*</span></label>
                  <select v-model="questionForm.subtest" class="form-input" required>
                    <option value="">Pilih Subtest</option>
                    <option v-for="subtest in subtests" :key="subtest.id" :value="subtest.id">
                      {{ subtest.name }}
                    </option>
                  </select>
                </div>

                <div class="form-group">
                  <label>Tipe Soal <span class="required">*</span></label>
                  <select v-model="questionForm.question_type" class="form-input" required>
                    <option value="multiple_choice">Pilihan Ganda</option>
                    <option value="essay">Essay</option>
                  </select>
                </div>
              </div>

              <div class="form-group">
                <label>Pertanyaan <span class="required">*</span></label>
                <textarea 
                  v-model="questionForm.question_text" 
                  class="form-textarea"
                  rows="4"
                  required
                ></textarea>
              </div>

              <div class="form-group">
                <label>Gambar Soal (opsional)</label>
                <input 
                  type="file" 
                  accept="image/*"
                  multiple
                  class="form-input"
                  @change="handleQuestionImages"
                />
                <div v-if="questionImagePreviews.length" class="image-preview-list">
                  <div v-for="(src, idx) in questionImagePreviews" :key="idx" class="image-preview-item">
                    <img :src="src" alt="Preview" />
                  </div>
                </div>
              </div>

              <div v-if="questionForm.question_type === 'multiple_choice'">
                <div class="form-group" v-for="choice in ['a', 'b', 'c', 'd', 'e']" :key="choice">
                  <label>Pilihan {{ choice.toUpperCase() }}</label>
                  <input 
                    v-model="questionForm[`choice_${choice}`]" 
                    type="text"
                    class="form-input"
                  />
                  <div class="choice-upload">
                    <input 
                      type="file" 
                      accept="image/*"
                      class="form-input"
                      @change="handleChoiceImage(choice, $event)"
                    />
                    <div v-if="choiceImagePreviews[choice]" class="image-preview-inline">
                      <img :src="choiceImagePreviews[choice]" alt="Preview pilihan" />
                    </div>
                  </div>
                </div>

                <div class="form-group">
                  <label>Jawaban Benar <span class="required">*</span></label>
                  <select v-model="questionForm.correct_answer" class="form-input" required>
                    <option value="">Pilih jawaban</option>
                    <option value="A">A</option>
                    <option value="B">B</option>
                    <option value="C">C</option>
                    <option value="D">D</option>
                    <option value="E">E</option>
                  </select>
                </div>
              </div>

              <div class="form-grid">
                <div class="form-group">
                  <label>Kesulitan <span class="required">*</span></label>
                  <select v-model="questionForm.difficulty" class="form-input" required>
                    <option value="easy">Mudah</option>
                    <option value="medium">Sedang</option>
                    <option value="hard">Sulit</option>
                  </select>
                </div>

                <div class="form-group">
                  <label>Status</label>
                  <select v-model="questionForm.is_active" class="form-input">
                    <option :value="true">Aktif</option>
                    <option :value="false">Nonaktif</option>
                  </select>
                </div>
              </div>

              <div class="form-section">
                <h4>Parameter IRT (Opsional)</h4>
                <div class="form-grid">
                  <div class="form-group">
                    <label>Discrimination (a)</label>
                    <input 
                      v-model.number="questionForm.discrimination" 
                      type="number"
                      step="0.01"
                      min="0"
                      max="2"
                      class="form-input"
                    />
                  </div>

                  <div class="form-group">
                    <label>Difficulty IRT (b)</label>
                    <input 
                      v-model.number="questionForm.difficulty_irt" 
                      type="number"
                      step="0.01"
                      min="-3"
                      max="3"
                      class="form-input"
                    />
                  </div>

                  <div class="form-group">
                    <label>Guessing (c)</label>
                    <input 
                      v-model.number="questionForm.guessing" 
                      type="number"
                      step="0.01"
                      min="0"
                      max="0.5"
                      class="form-input"
                    />
                  </div>
                </div>
              </div>
            </form>
          </div>
          
          <div class="modal-footer">
            <button @click="closeCreateModal" class="btn btn-secondary">
              Batal
            </button>
            <button 
              @click="saveQuestion" 
              class="btn btn-success"
              :disabled="saving"
            >
              {{ saving ? 'Menyimpan...' : 'Simpan' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { questionsService, examsService } from '../services/api'
import AdminLayout from '../components/AdminLayout.vue'
import { useAdminNotifications } from '../utils/adminNotifications'

const { notify, confirmDialog } = useAdminNotifications()

// Data
const questions = ref([])
const subtests = ref([])
const totalCount = ref(0)
const loading = ref(false)
const importing = ref(false)
const downloadingTemplate = ref(false)
const saving = ref(false)

// Filters
const filters = ref({
  subtestId: '',
  type: '',
  difficulty: '',
  isActive: ''
})
const searchQuery = ref('')
const currentPage = ref(1)
const itemsPerPage = 10

// Modals
const showImportModal = ref(false)
const showCreateModal = ref(false)
const editingQuestion = ref(null)

// Forms
const importForm = ref({
  subtestId: '',
  file: null
})

const importResult = ref(null)

const questionForm = ref({
  subtest: '',
  question_text: '',
  question_type: 'multiple_choice',
  difficulty: 'medium',
  choice_a: '',
  choice_b: '',
  choice_c: '',
  choice_d: '',
  choice_e: '',
  correct_answer: '',
  is_active: true,
  discrimination: null,
  difficulty_irt: null,
  guessing: null,
  question_images: [],
  choice_a_image: null,
  choice_b_image: null,
  choice_c_image: null,
  choice_d_image: null,
  choice_e_image: null
})

const questionImagePreviews = ref([])
const choiceImagePreviews = ref({ a: null, b: null, c: null, d: null, e: null })

// Computed
const totalQuestions = computed(() => totalCount.value)
const activeQuestions = computed(() => questions.value.filter(q => q.is_active).length)
const questionsByType = computed(() => {
  return questions.value.reduce((acc, q) => {
    acc[q.question_type] = (acc[q.question_type] || 0) + 1
    return acc
  }, {})
})

const totalPages = computed(() => Math.ceil(totalCount.value / itemsPerPage))

// Methods
onMounted(async () => {
  await loadSubtests()
  await loadQuestions()
})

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

const loadQuestions = async () => {
  loading.value = true
  try {
    const params = {
      subtest: filters.value.subtestId || null,
      difficulty: filters.value.difficulty || null,
      is_active: filters.value.isActive !== '' ? filters.value.isActive : null,
      search: searchQuery.value || null,
      page: currentPage.value,
      page_size: itemsPerPage
    }
    
    // Remove null params
    const cleanParams = Object.fromEntries(
      Object.entries(params).filter(([_, v]) => v !== null)
    )
    
    const result = await questionsService.getQuestions(cleanParams)
    if (result.success) {
      const data = result.data
      // Handle both paginated and non-paginated responses
      if (Array.isArray(data)) {
        questions.value = data
        totalCount.value = data.length
      } else if (data?.results && Array.isArray(data.results)) {
        // Paginated response from API
        questions.value = data.results
        totalCount.value = data.count || data.results.length
      } else {
        questions.value = [data] || []
        totalCount.value = 1
      }
      console.log(`✅ Loaded ${questions.value.length} of ${totalCount.value} questions (page ${currentPage.value})`)
    }
  } catch (error) {
    console.error('Error loading questions:', error)
  } finally {
    loading.value = false
  }
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    importForm.value.file = file
  }
}

const handleQuestionImages = (event) => {
  const files = Array.from(event.target.files || [])
  questionForm.value.question_images = files
  questionImagePreviews.value = files.map(file => URL.createObjectURL(file))
}

const handleChoiceImage = (choiceKey, event) => {
  const file = event.target.files?.[0] || null
  const field = `choice_${choiceKey}_image`
  questionForm.value[field] = file
  choiceImagePreviews.value = {
    ...choiceImagePreviews.value,
    [choiceKey]: file ? URL.createObjectURL(file) : null
  }
}

const importQuestions = async () => {
  if (!importForm.value.file || !importForm.value.subtestId) {
    notify?.({ type: 'warning', title: 'Lengkapi Data', message: 'Pilih file dan subtest terlebih dahulu' })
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
      const payload = result.data?.import_log || result.data || {}
      importResult.value = {
        success: payload.success ?? true,
        ...payload
      }
      await loadQuestions()
      
      setTimeout(() => {
        if (importResult.value.success) {
          showImportModal.value = false
          importForm.value = { subtestId: '', file: null }
          importResult.value = null
        }
      }, 3000)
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

const downloadTemplate = async () => {
  downloadingTemplate.value = true
  try {
    const result = await questionsService.downloadTemplate()
    if (result.success) {
      const blob = new Blob([
        result.data
      ], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = 'template_soal_utbk.xlsx'
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } else {
      notify?.({ type: 'error', title: 'Gagal', message: 'Gagal mengunduh template: ' + result.error })
    }
  } catch (error) {
    console.error('Error downloading template:', error)
    notify?.({ type: 'error', title: 'Gagal', message: 'Gagal mengunduh template' })
  } finally {
    downloadingTemplate.value = false
  }
}

const editQuestion = (question) => {
  editingQuestion.value = question
  questionForm.value = {
    subtest: question.subtest,
    question_text: question.question_text,
    question_type: question.question_type,
    difficulty: question.difficulty,
    choice_a: question.choice_a || '',
    choice_b: question.choice_b || '',
    choice_c: question.choice_c || '',
    choice_d: question.choice_d || '',
    choice_e: question.choice_e || '',
    correct_answer: question.correct_answer || '',
    is_active: question.is_active,
    discrimination: question.discrimination,
    difficulty_irt: question.difficulty_irt,
    guessing: question.guessing,
    question_images: [],
    choice_a_image: null,
    choice_b_image: null,
    choice_c_image: null,
    choice_d_image: null,
    choice_e_image: null
  }
  questionImagePreviews.value = []
  choiceImagePreviews.value = { a: null, b: null, c: null, d: null, e: null }
  showCreateModal.value = true
}

const closeCreateModal = () => {
  showCreateModal.value = false
  editingQuestion.value = null
  questionForm.value = {
    subtest: '',
    question_text: '',
    question_type: 'multiple_choice',
    difficulty: 'medium',
    choice_a: '',
    choice_b: '',
    choice_c: '',
    choice_d: '',
    choice_e: '',
    correct_answer: '',
    is_active: true,
    discrimination: null,
    difficulty_irt: null,
    guessing: null,
    question_images: [],
    choice_a_image: null,
    choice_b_image: null,
    choice_c_image: null,
    choice_d_image: null,
    choice_e_image: null
  }
  questionImagePreviews.value = []
  choiceImagePreviews.value = { a: null, b: null, c: null, d: null, e: null }
}

const saveQuestion = async () => {
  saving.value = true
  try {
    const result = editingQuestion.value 
      ? await questionsService.updateQuestion(editingQuestion.value.id, questionForm.value)
      : await questionsService.createQuestion(questionForm.value)

    if (result.success) {
      await loadQuestions()
      closeCreateModal()
      notify?.({
        type: 'success',
        title: 'Berhasil',
        message: editingQuestion.value ? 'Soal berhasil diupdate' : 'Soal berhasil ditambahkan'
      })
    } else {
      notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menyimpan soal: ' + result.error })
    }
  } catch (error) {
    console.error('Error saving question:', error)
    notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menyimpan soal' })
  } finally {
    saving.value = false
  }
}

const toggleQuestionStatus = async (question) => {
  try {
    const result = await questionsService.patchQuestion(question.id, {
      is_active: !question.is_active
    })
    if (result.success) {
      await loadQuestions()
    }
  } catch (error) {
    console.error('Error toggling question status:', error)
  }
}

const deleteQuestion = async (question) => {
  if (confirmDialog) {
    const ok = await confirmDialog({
      title: 'Hapus Soal',
      message: 'Apakah Anda yakin ingin menghapus soal ini?',
      okText: 'Ya, hapus',
      cancelText: 'Batal'
    })
    if (!ok) return
  } else {
    // fallback if layout provider is not present
    return
  }

  try {
    const result = await questionsService.deleteQuestion(question.id)
    if (result.success) {
      await loadQuestions()
      notify?.({ type: 'success', title: 'Berhasil', message: 'Soal berhasil dihapus' })
    } else {
      notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menghapus soal: ' + result.error })
    }
  } catch (error) {
    console.error('Error deleting question:', error)
    notify?.({ type: 'error', title: 'Gagal', message: 'Gagal menghapus soal' })
  }
}

const changePage = async (page) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    await loadQuestions()
  }
}

let debounceTimer
const debouncedSearch = () => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(async () => {
    currentPage.value = 1
    await loadQuestions()
  }, 300)
}

// Helpers
const getChoices = (question) => {
  const orderToLetter = { 1: 'a', 2: 'b', 3: 'c', 4: 'd', 5: 'e' }
  const result = { a: null, b: null, c: null, d: null, e: null }

  if (Array.isArray(question.choices)) {
    question.choices.forEach(choice => {
      const letter = orderToLetter[choice.order]
      if (letter) {
        result[letter] = {
          text: choice.choice_text,
          image: choice.image
        }
      }
    })
  }

  const fallback = {
    a: question.choice_a,
    b: question.choice_b,
    c: question.choice_c,
    d: question.choice_d,
    e: question.choice_e
  }

  Object.keys(result).forEach(key => {
    if (!result[key]) {
      result[key] = { text: fallback[key] || '', image: null }
    }
  })

  return result
}

const isCorrectAnswer = (key, correctAnswer) => {
  return key.toUpperCase() === correctAnswer?.toUpperCase()
}

const getDifficultyClass = (difficulty) => {
  const classes = {
    easy: 'badge-success',
    medium: 'badge-warning',
    hard: 'badge-danger'
  }
  return classes[difficulty] || 'badge-secondary'
}

const getDifficultyLabel = (difficulty) => {
  const labels = {
    easy: 'Mudah',
    medium: 'Sedang',
    hard: 'Sulit'
  }
  return labels[difficulty] || difficulty
}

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
.questions-page {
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
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-success {
  background: #10b981;
  color: white;
}

.btn-success:hover {
  background: #059669;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background: #5a6268;
}

.btn-icon {
  font-size: 1.2rem;
}

.filters-card {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  margin-bottom: 2rem;
}

.filters-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.filter-item label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #2c3e50;
  font-size: 0.9rem;
}

.form-select, .form-input {
  width: 100%;
  padding: 0.6rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  outline: none;
  transition: border-color 0.2s;
}

.form-select:focus, .form-input:focus {
  border-color: #667eea;
}

.search-box {
  position: relative;
}

.search-input {
  width: 100%;
  padding: 0.75rem 3rem 0.75rem 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.2s;
}

.search-input:focus {
  border-color: #667eea;
}

.search-icon {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  font-size: 1.2rem;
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

.stat-value {
  font-size: 2.5rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 0.5rem;
}

.stat-label {
  color: #666;
  font-size: 0.9rem;
}

.questions-container {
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

.questions-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.question-card {
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 1.5rem;
  transition: box-shadow 0.2s;
}

.question-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.question-header {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  margin-bottom: 1rem;
}

.question-number {
  background: #667eea;
  color: white;
  width: 35px;
  height: 35px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
}

.question-meta {
  flex: 1;
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.badge {
  display: inline-block;
  padding: 0.3rem 0.8rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
}

.badge-subtest {
  background: #e3f2fd;
  color: #1976d2;
}

.badge-success {
  background: #d1fae5;
  color: #065f46;
}

.badge-warning {
  background: #fef3c7;
  color: #92400e;
}

.badge-danger {
  background: #fee2e2;
  color: #991b1b;
}

.badge-secondary {
  background: #f3f4f6;
  color: #6b7280;
}

.question-actions {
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

.question-body {
  margin-bottom: 1rem;
}

.question-images {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
  margin: 0.5rem 0 1rem 0;
}

.question-thumb {
  width: 120px;
  height: 120px;
  object-fit: cover;
  border-radius: 8px;
  border: 1px solid #eee;
}

.question-text {
  font-size: 1.05rem;
  line-height: 1.6;
  color: #2c3e50;
  margin-bottom: 1rem;
}

.choices-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-top: 1rem;
}

.choice-item {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 6px;
  border: 2px solid transparent;
  transition: all 0.2s;
}

.choice-item.correct {
  background: #d1fae5;
  border-color: #10b981;
}

.choice-content {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.choice-thumb {
  width: 64px;
  height: 64px;
  object-fit: cover;
  border-radius: 6px;
  border: 1px solid #eee;
}

.choice-label {
  font-weight: bold;
  color: #667eea;
  min-width: 25px;
}

.choice-text {
  flex: 1;
  color: #2c3e50;
}

.correct-mark {
  color: #10b981;
  font-weight: bold;
  font-size: 1.2rem;
}

.question-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 1rem;
  border-top: 1px solid #eee;
  font-size: 0.85rem;
  color: #666;
}

.irt-params {
  display: flex;
  gap: 1rem;
}

.param-item {
  background: #f8f9fa;
  padding: 0.3rem 0.6rem;
  border-radius: 4px;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
  padding-top: 1rem;
  border-top: 1px solid #eee;
}

.pagination-btn {
  padding: 0.5rem 1rem;
  border: 1px solid #ddd;
  background: white;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.pagination-btn:hover:not(:disabled) {
  background: #667eea;
  color: white;
  border-color: #667eea;
}

.pagination-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.pagination-info {
  font-weight: 500;
  color: #2c3e50;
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

.modal-content.large {
  max-width: 800px;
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

.form-textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-family: inherit;
  font-size: 1rem;
  outline: none;
  resize: vertical;
  transition: border-color 0.2s;
}

.form-textarea:focus {
  border-color: #667eea;
}

.file-upload {
  position: relative;
}

.file-input {
  display: none;
}

.file-label {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  border: 2px dashed #ddd;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.file-label:hover {
  border-color: #667eea;
  background: #f8f9fa;
}

.template-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-top: 0.75rem;
  flex-wrap: wrap;
}

.file-icon {
  font-size: 1.5rem;
}

.help-text {
  display: block;
  margin-top: 0.5rem;
  color: #666;
  font-size: 0.85rem;
}

.import-result {
  margin-top: 1.5rem;
}

.alert {
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1rem;
}

.alert-success {
  background: #d1fae5;
  border: 1px solid #10b981;
  color: #065f46;
}

.alert-error {
  background: #fee2e2;
  border: 1px solid #ef4444;
  color: #991b1b;
}

.alert h4 {
  margin: 0 0 0.5rem 0;
}

.result-stats {
  display: flex;
  gap: 1.5rem;
  margin-top: 1rem;
}

.result-stat {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.result-label {
  font-size: 0.85rem;
  opacity: 0.8;
}

.result-value {
  font-size: 1.5rem;
  font-weight: bold;
}

.result-value.success {
  color: #10b981;
}

.result-value.error {
  color: #ef4444;
}

.error-log {
  margin-top: 1rem;
  padding: 1rem;
  background: white;
  border-radius: 6px;
}

.error-log pre {
  margin: 0.5rem 0 0 0;
  font-size: 0.85rem;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.format-guide {
  margin-top: 1.5rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
}

.format-guide h4 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
}

.guide-content ul {
  margin: 0.5rem 0;
  padding-left: 1.5rem;
}

.guide-content li {
  margin-bottom: 0.25rem;
}

.guide-content code {
  background: #e3f2fd;
  padding: 0.2rem 0.4rem;
  border-radius: 3px;
  font-size: 0.9rem;
  color: #1976d2;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.form-section {
  margin-top: 2rem;
  padding-top: 1.5rem;
  border-top: 1px solid #eee;
}

.form-section h4 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.image-preview-list {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
  margin-top: 0.5rem;
}

.image-preview-item img,
.image-preview-inline img {
  width: 120px;
  height: 120px;
  object-fit: cover;
  border-radius: 8px;
  border: 1px solid #eee;
}

.choice-upload {
  margin-top: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 1rem;
  }

  .header-actions {
    width: 100%;
  }

  .header-actions .btn {
    flex: 1;
  }

  .filters-grid {
    grid-template-columns: 1fr;
  }

  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .question-header {
    flex-wrap: wrap;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
