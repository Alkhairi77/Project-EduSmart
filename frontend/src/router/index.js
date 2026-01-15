import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

// Import views
import LandingPage from '../views/LandingPage.vue'
import Login from '../views/Login.vue'
import RegisterView from '../views/RegisterView.vue'
import Home from '../views/Home.vue'
import Exams from '../views/Exams.vue'
import StudentExams from '../views/StudentExams.vue'
import ExamDetail from '../views/ExamDetail.vue'
import Results from '../views/Results.vue'
import AdminResults from '../views/AdminResults.vue'
import Admin from '../views/Admin.vue'
import AdminQuestions from '../views/AdminQuestions.vue'
import AdminSubtests from '../views/AdminSubtests.vue'
import IRTAdmin from '../views/IRTAdmin.vue'
import AdminStudents from '../views/AdminStudents.vue'

const routes = [
  {
    path: '/',
    name: 'Landing',
    component: LandingPage,
    meta: { requiresAuth: false }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Home,
    meta: { requiresAuth: true }
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: RegisterView,
    meta: { requiresAuth: false }
  },
  {
    path: '/exams',
    name: 'Exams',
    component: StudentExams,
    meta: { requiresAuth: true, role: 'student' }
  },
  {
    path: '/student-exams',
    name: 'StudentExams',
    component: StudentExams,
    meta: { requiresAuth: true, role: 'student' }
  },
  {
    path: '/exam/:id',
    name: 'ExamDetail',
    component: ExamDetail,
    meta: { requiresAuth: true, role: 'student' }
  },
  {
    path: '/results',
    name: 'Results',
    component: Results,
    meta: { requiresAuth: true, role: 'student' }
  },
  {
    path: '/admin',
    name: 'Admin',
    component: Home,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/questions',
    name: 'AdminQuestions',
    component: AdminQuestions,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/subtests',
    name: 'AdminSubtests',
    component: AdminSubtests,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/exams',
    name: 'AdminExams',
    component: Exams,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/results',
    name: 'AdminResults',
    component: AdminResults,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/irt',
    name: 'AdminIRT',
    component: IRTAdmin,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/students',
    name: 'AdminStudents',
    component: AdminStudents,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/irt-admin',
    name: 'IRTAdmin',
    component: IRTAdmin,
    meta: { requiresAuth: true, role: 'admin' }
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // Check if route requires authentication
  if (to.meta?.requiresAuth && !userStore.isAuthenticated) {
    next('/login')
    return
  }
  
  // If authenticated and trying to access landing page, redirect to dashboard
  if (to.name === 'Landing' && userStore.isAuthenticated) {
    next('/dashboard')
    return
  }
  
  // Check if user is already logged in and trying to access login page
  if (to.name === 'Login' && userStore.isAuthenticated) {
    next('/dashboard')
    return
  }
  
  // Check role-based access
  if (to.meta?.role && userStore.user?.user_type !== to.meta.role) {
    next('/dashboard')
    return
  }
  
  next()
})

export default router
