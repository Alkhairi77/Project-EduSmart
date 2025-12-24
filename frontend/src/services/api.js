import api, { handleApiError } from '../utils/api'

// Authentication Service
export const authService = {
  // Login user
  async login(credentials) {
    try {
      const response = await api.post('auth/login/', credentials)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Logout user
  async logout(refreshToken) {
    try {
      const response = await api.post('auth/logout/', { refresh: refreshToken })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get current user profile
  async getProfile() {
    try {
      const response = await api.get('auth/profile/')
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get list of students (admin only)
  async getStudents() {
    try {
      const response = await api.get('auth/students/')
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Refresh token
  async refreshToken(refreshToken) {
    try {
      const response = await api.post('auth/token/refresh/', { refresh: refreshToken })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  }
}

// Questions Service
export const questionsService = {
  buildQuestionFormData(questionData) {
    const formData = new FormData()

    const append = (key, value) => {
      if (value === undefined || value === null) return
      if (Array.isArray(value)) {
        value.forEach(v => formData.append(key, v))
        return
      }
      formData.append(key, value)
    }

    append('subtest', questionData.subtest)
    append('question_type', questionData.question_type)
    append('question_text', questionData.question_text)
    append('difficulty', questionData.difficulty)
    append('discrimination', questionData.discrimination)
    append('difficulty_irt', questionData.difficulty_irt)
    append('guessing', questionData.guessing)
    append('is_active', questionData.is_active)

    // simple choices
    append('choice_a', questionData.choice_a)
    append('choice_b', questionData.choice_b)
    append('choice_c', questionData.choice_c)
    append('choice_d', questionData.choice_d)
    append('choice_e', questionData.choice_e)
    append('correct_answer', questionData.correct_answer)

    // question images (multiple)
    if (questionData.question_images && questionData.question_images.length) {
      questionData.question_images.forEach(img => append('question_images', img))
    }

    // choice images
    append('choice_a_image', questionData.choice_a_image)
    append('choice_b_image', questionData.choice_b_image)
    append('choice_c_image', questionData.choice_c_image)
    append('choice_d_image', questionData.choice_d_image)
    append('choice_e_image', questionData.choice_e_image)

    return formData
  },

  // Get all questions
  async getQuestions(params = {}) {
    try {
      // Convert filter params to API format
      const apiParams = {}
      if (params.subtest) apiParams.subtest_id = params.subtest
      if (params.difficulty) apiParams.difficulty = params.difficulty
      if (params.is_active !== undefined && params.is_active !== null && params.is_active !== '') {
        apiParams.is_active = params.is_active === 'true' || params.is_active === true
      }
      if (params.search) apiParams.search = params.search
      if (params.page) apiParams.page = params.page
      if (params.page_size) apiParams.page_size = params.page_size
      
      const response = await api.get('questions/questions/', { params: apiParams })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Create new question
  async createQuestion(questionData) {
    try {
      const response = await api.post('questions/questions/', this.buildQuestionFormData(questionData), {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Update question
  async updateQuestion(questionId, questionData) {
    try {
      const response = await api.put(`questions/questions/${questionId}/`, this.buildQuestionFormData(questionData), {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Partial update question (PATCH)
  async patchQuestion(questionId, questionData) {
    try {
      const response = await api.patch(`questions/questions/${questionId}/`, this.buildQuestionFormData(questionData), {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Delete question
  async deleteQuestion(questionId) {
    try {
      await api.delete(`questions/questions/${questionId}/`)
      return { success: true }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Import questions from Excel
  async importQuestionsFromExcel(file, subtestId) {
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('subtest_id', subtestId)
      
      const response = await api.post('questions/import-excel/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Download Excel template for question import
  async downloadTemplate() {
    try {
      const response = await api.get('questions/import-template/', {
        responseType: 'blob'
      })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  }
}

// Exams Service
export const examsService = {
  // Get all subtests
  async getSubtests() {
    try {
      const response = await api.get('exams/subtests/')
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Create new subtest
  async createSubtest(subtestData) {
    try {
      const response = await api.post('exams/subtests/', subtestData)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Update subtest
  async updateSubtest(subtestId, subtestData) {
    try {
      const response = await api.put(`exams/subtests/${subtestId}/`, subtestData)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Delete subtest
  async deleteSubtest(subtestId) {
    try {
      await api.delete(`exams/subtests/${subtestId}/`)
      return { success: true }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get all exams

  async getExams() {
    try {
      const response = await api.get('exams/exams/')
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Create new exam

  async createExam(examData) {
    try {
      const response = await api.post('exams/exams/', examData)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get active exams (for students)

  async getActiveExams() {
    try {
      const response = await api.get('exams/exams/active/')
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get exam detail

  async getExamDetail(examId) {
    try {
      const response = await api.get(`exams/exams/${examId}/`)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Join an exam - register as participant without consuming attempts
  async joinExam(examId) {
    try {
      const response = await api.post(`exams/exams/${examId}/join/`)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Start an exam (students only) - consumes an attempt
  async startExam(examId, payload = {}) {
    try {
      const response = await api.post(`exams/exams/${examId}/start/`, payload)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Submit an exam (students only)

  async submitExam(examId) {
    try {
      const response = await api.post(`exams/exams/${examId}/submit/`)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Update exam

  async updateExam(examId, examData) {
    try {
      const response = await api.put(`exams/exams/${examId}/`, examData)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Delete exam

  async deleteExam(examId) {
    try {
      await api.delete(`exams/exams/${examId}/`)
      return { success: true }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  }
}

// Results Service
export const resultsService = {
  // Get exam results
  async getResults() {
    try {
      const response = await api.get('results/results/')
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get recent results (students only)
  async getRecentResults() {
    try {
      const response = await api.get('results/results/recent/')
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Submit an answer
  async submitAnswer(answerData) {
    try {
      const response = await api.post('results/answers/submit/', answerData)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Calculate exam result (admin only)
  async calculateResult(participationId) {
    try {
      const response = await api.post(`results/results/${participationId}/calculate/`)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get basic summary (correct/wrong) for a participation (admin only)
  async getResultSummary(participationId) {
    try {
      const response = await api.get(`results/results/${participationId}/summary/`)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get exam rankings
  async getExamRankings(examId) {
    try {
      const response = await api.get(`results/rankings/exam/${examId}/`)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // List invalid IRT parameters (admin only)
  async getInvalidIRTParameters() {
    try {
      const response = await api.get('results/irt-parameters/invalid/')
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Get student answers for an exam
  async getStudentAnswers(examId) {
    try {
      const response = await api.get(`results/answers/exam/${examId}/`)
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Download result PDF
  async downloadResultPDF(resultId) {
    try {
      const response = await api.get(`results/results/${resultId}/download-pdf/`, {
        responseType: 'blob'
      })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  },

  // Download summary PDF (admin only)
  async downloadResultsSummaryPDF(examId = null) {
    try {
      const params = examId ? { exam_id: examId } : {}
      const response = await api.get('results/results/download-summary-pdf/', {
        params,
        responseType: 'blob'
      })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: handleApiError(error) }
    }
  }
}