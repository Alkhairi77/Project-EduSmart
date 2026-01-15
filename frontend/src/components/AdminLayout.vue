<template>
  <div class="admin-layout">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <div class="sidebar-brand">
          <img v-if="!sidebarCollapsed" src="@/assets/images/logo1.png" alt="EduSmart Logo" class="sidebar-logo">
          <span v-if="!sidebarCollapsed" class="brand-text">EduSmart</span>
          <button @click="toggleSidebar" class="toggle-btn">
            <i class="icon">{{ sidebarCollapsed ? '☰' : '✕' }}</i>
          </button>
        </div>
      </div>
      
      <nav class="sidebar-nav">
        <router-link to="/admin" class="nav-item" active-class="active">
          <div class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12.5812 2.68627C12.2335 2.43791 11.7664 2.43791 11.4187 2.68627L1.9187 9.47198L3.08118 11.0994L11.9999 4.7289L20.9187 11.0994L22.0812 9.47198L12.5812 2.68627ZM19.5812 12.6863L12.5812 7.68627C12.2335 7.43791 11.7664 7.43791 11.4187 7.68627L4.4187 12.6863C4.15591 12.874 3.99994 13.177 3.99994 13.5V20C3.99994 20.5523 4.44765 21 4.99994 21H18.9999C19.5522 21 19.9999 20.5523 19.9999 20V13.5C19.9999 13.177 19.844 12.874 19.5812 12.6863ZM5.99994 19V14.0146L11.9999 9.7289L17.9999 14.0146V19H5.99994Z"></path></svg>
          </div>
          <span v-if="!sidebarCollapsed">Beranda</span>
        </router-link>
        
        <router-link to="/admin/questions" class="nav-item" active-class="active">
          <div class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M19 22H5C3.34315 22 2 20.6569 2 19V3C2 2.44772 2.44772 2 3 2H17C17.5523 2 18 2.44772 18 3V15H22V19C22 20.6569 20.6569 22 19 22ZM18 17V19C18 19.5523 18.4477 20 19 20C19.5523 20 20 19.5523 20 19V17H18ZM16 20V4H4V19C4 19.5523 4.44772 20 5 20H16ZM6 7H14V9H6V7ZM6 11H14V13H6V11ZM6 15H11V17H6V15Z"></path></svg></div>
          <span v-if="!sidebarCollapsed">Soal</span>
        </router-link>
        
        <router-link to="/admin/subtests" class="nav-item" active-class="active">
          <div class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12.4142 5H21C21.5523 5 22 5.44772 22 6V20C22 20.5523 21.5523 21 21 21H3C2.44772 21 2 20.5523 2 20V4C2 3.44772 2.44772 3 3 3H10.4142L12.4142 5ZM8 19H20V11H8V19ZM6 19V10C6 9.44772 6.44772 9 7 9H20V7H11.5858L9.58579 5H4V19H6Z"></path></svg>
          </div>
          <span v-if="!sidebarCollapsed">Subtest</span>
        </router-link>
        
        <router-link to="/admin/exams" class="nav-item" active-class="active">
          <div class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M13 21V23H11V21H3C2.44772 21 2 20.5523 2 20V4C2 3.44772 2.44772 3 3 3H9C10.1947 3 11.2671 3.52375 12 4.35418C12.7329 3.52375 13.8053 3 15 3H21C21.5523 3 22 3.44772 22 4V20C22 20.5523 21.5523 21 21 21H13ZM20 19V5H15C13.8954 5 13 5.89543 13 7V19H20ZM11 19V7C11 5.89543 10.1046 5 9 5H4V19H11Z"></path></svg>
          </div>
          <span v-if="!sidebarCollapsed">Ujian</span>
        </router-link>
        
        <router-link to="/admin/results" class="nav-item" active-class="active">
          <div class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M13.0049 16.9409V19.0027H18.0049V21.0027H6.00488V19.0027H11.0049V16.9409C7.05857 16.4488 4.00488 13.0824 4.00488 9.00275V3.00275H20.0049V9.00275C20.0049 13.0824 16.9512 16.4488 13.0049 16.9409ZM6.00488 5.00275V9.00275C6.00488 12.3165 8.69117 15.0027 12.0049 15.0027C15.3186 15.0027 18.0049 12.3165 18.0049 9.00275V5.00275H6.00488ZM1.00488 5.00275H3.00488V9.00275H1.00488V5.00275ZM21.0049 5.00275H23.0049V9.00275H21.0049V5.00275Z"></path></svg>
          </div>
          <span v-if="!sidebarCollapsed">Hasil</span>
        </router-link>
        
        <router-link to="/admin/irt" class="nav-item" active-class="active">
          <div class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M5 3V19H21V21H3V3H5ZM19.9393 5.93934L22.0607 8.06066L16 14.1213L13 11.121L9.06066 15.0607L6.93934 12.9393L13 6.87868L16 9.879L19.9393 5.93934Z"></path></svg>
          </div>
          <span v-if="!sidebarCollapsed">IRT Analysis</span>
        </router-link>
        
        <router-link to="/admin/students" class="nav-item" active-class="active">
          <div class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M2 22C2 17.5817 5.58172 14 10 14C14.4183 14 18 17.5817 18 22H16C16 18.6863 13.3137 16 10 16C6.68629 16 4 18.6863 4 22H2ZM10 13C6.685 13 4 10.315 4 7C4 3.685 6.685 1 10 1C13.315 1 16 3.685 16 7C16 10.315 13.315 13 10 13ZM10 11C12.21 11 14 9.21 14 7C14 4.79 12.21 3 10 3C7.79 3 6 4.79 6 7C6 9.21 7.79 11 10 11ZM18.2837 14.7028C21.0644 15.9561 23 18.752 23 22H21C21 19.564 19.5483 17.4671 17.4628 16.5271L18.2837 14.7028ZM17.5962 3.41321C19.5944 4.23703 21 6.20361 21 8.5C21 11.3702 18.8042 13.7252 16 13.9776V11.9646C17.6967 11.7222 19 10.264 19 8.5C19 7.11935 18.2016 5.92603 17.041 5.35635L17.5962 3.41321Z"></path></svg>
          </div>
          <span v-if="!sidebarCollapsed">Siswa</span>
        </router-link>
      </nav>
    </aside>

    <!-- Main Content Area -->
    <div class="main-container">
      <!-- Top Navbar -->
      <header class="navbar">
        <div class="navbar-left">
          <h1 class="page-title">{{ pageTitle }}</h1>
        </div>
        
        <div class="navbar-right">
          <!-- Search -->
          <div class="search-box">
            <input 
              type="text" 
              v-model="searchQuery" 
              placeholder="Cari..." 
              @keyup.enter="handleSearch"
            />
            <i class="icon">🔍</i>
          </div>
          
          <!-- Notifications -->
          <div class="navbar-item notification-dropdown" @click="toggleNotifications">
            <i class="icon">🔔</i>
            <span v-if="unreadCount > 0" class="badge">{{ unreadCount }}</span>
            
            <div v-if="showNotifications" class="dropdown-menu notifications-menu">
              <div class="dropdown-header">
                <h4>Notifikasi</h4>
                <button @click="markAllRead" class="text-btn">Tandai semua dibaca</button>
              </div>
              <div class="notifications-list">
                <div 
                  v-for="notif in notifications" 
                  :key="notif.id" 
                  class="notification-item"
                  :class="{ unread: !notif.read }"
                >
                  <p class="notif-message">{{ notif.message }}</p>
                  <span class="notif-time">{{ formatTime(notif.created_at) }}</span>
                </div>
                <div v-if="notifications.length === 0" class="no-notifications">
                  Tidak ada notifikasi
                </div>
              </div>
            </div>
          </div>
          
          <!-- Profile Dropdown -->
          <div class="navbar-item profile-dropdown" @click="toggleProfile">
            <div class="profile-avatar">
              <span>{{ userInitials }}</span>
            </div>
            <span class="profile-name">{{ userName }}</span>
            <i class="icon">▼</i>
            
            <div v-if="showProfile" class="dropdown-menu profile-menu">
              <router-link to="/profile" class="dropdown-item">
                <i class="icon">👤</i> Profil
              </router-link>
              <router-link to="/settings" class="dropdown-item">
                <i class="icon">⚙️</i> Pengaturan
              </router-link>
              <div class="dropdown-divider"></div>
              <button @click="handleLogout" class="dropdown-item logout-btn">
                <i class="icon">🚪</i> Logout
              </button>
            </div>
          </div>
        </div>
      </header>

      <!-- Page Content -->
      <main class="content">
        <slot></slot>
      </main>
    </div>
  </div>

  <!-- Toast Notifications (Popup Cards) -->
  <div class="toast-container" aria-live="polite" aria-relevant="additions removals">
    <div
      v-for="t in toasts"
      :key="t.id"
      class="toast-card"
      :class="`toast-${t.type}`"
      role="status"
    >
      <div class="toast-icon">{{ toastIcon(t.type) }}</div>
      <div class="toast-body">
        <div class="toast-title">{{ t.title }}</div>
        <div class="toast-message">{{ t.message }}</div>
      </div>
      <button class="toast-close" @click="removeToast(t.id)" aria-label="Close">✕</button>
    </div>
  </div>

  <!-- Confirm Dialog (Popup Card) -->
  <div v-if="confirmState.open" class="confirm-overlay" @click="resolveConfirm(false)">
    <div class="confirm-card" @click.stop role="dialog" aria-modal="true">
      <div class="confirm-header">
        <div class="confirm-title">{{ confirmState.title }}</div>
        <button class="confirm-close" @click="resolveConfirm(false)" aria-label="Close">✕</button>
      </div>
      <div class="confirm-message">{{ confirmState.message }}</div>
      <div class="confirm-actions">
        <button class="btn btn-secondary" @click="resolveConfirm(false)">
          {{ confirmState.cancelText }}
        </button>
        <button class="btn btn-danger" @click="resolveConfirm(true)">
          {{ confirmState.okText }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useAdminNotifications } from '../utils/adminNotifications'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const sidebarCollapsed = ref(false)
const searchQuery = ref('')
const showNotifications = ref(false)
const showProfile = ref(false)

const notifications = ref([
  { id: 1, message: 'Ujian baru telah dibuat', read: false, created_at: new Date() },
  { id: 2, message: '5 siswa baru terdaftar', read: false, created_at: new Date(Date.now() - 3600000) },
  { id: 3, message: 'Upload soal berhasil', read: true, created_at: new Date(Date.now() - 7200000) }
])

// --- Global admin notifications (toast + confirm popup) ---
const {
  toasts,
  confirmState,
  resolveConfirm,
  removeToast,
  toastIcon
} = useAdminNotifications()

const pageTitle = computed(() => {
  const titles = {
    '/admin': 'Dashboard Admin',
    '/admin/questions': 'Manajemen Soal',
    '/admin/subtests': 'Manajemen Subtest',
    '/admin/exams': 'Manajemen Ujian',
    '/admin/results': 'Hasil Ujian',
    '/admin/irt': 'Analisis IRT',
    '/admin/students': 'Manajemen Siswa'
  }
  return titles[route.path] || 'Admin Panel'
})

const userName = computed(() => {
  const user = userStore.user
  return user?.first_name || user?.username || 'Admin'
})

const userInitials = computed(() => {
  const user = userStore.user
  if (user?.first_name && user?.last_name) {
    return `${user.first_name[0]}${user.last_name[0]}`.toUpperCase()
  }
  return (user?.username?.[0] || 'A').toUpperCase()
})

const unreadCount = computed(() => {
  return notifications.value.filter(n => !n.read).length
})

const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const handleSearch = () => {
  console.log('Search:', searchQuery.value)
  // Implement search functionality
}

const toggleNotifications = () => {
  showNotifications.value = !showNotifications.value
  showProfile.value = false
}

const toggleProfile = () => {
  showProfile.value = !showProfile.value
  showNotifications.value = false
}

const markAllRead = () => {
  notifications.value.forEach(n => n.read = true)
}

const formatTime = (date) => {
  const now = new Date()
  const diff = now - new Date(date)
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return 'Baru saja'
  if (minutes < 60) return `${minutes} menit lalu`
  if (hours < 24) return `${hours} jam lalu`
  return `${days} hari lalu`
}

const handleLogout = async () => {
  await userStore.logout()
  router.push('/')
}

// Close dropdowns when clicking outside
const handleClickOutside = (event) => {
  if (!event.target.closest('.notification-dropdown')) {
    showNotifications.value = false
  }
  if (!event.target.closest('.profile-dropdown')) {
    showProfile.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background-color: #f5f6fa;
}

/* Sidebar Styles */
.sidebar {
  width: 260px;
  background: #2858dc;
  color: white;
  transition: width 0.3s ease;
  position: fixed;
  height: 100vh;
  overflow-y: auto;
  z-index: 1000;
  left: 0;
  top: 0;
}

.sidebar.collapsed {
  width: 70px;
}

.sidebar-header {
  padding: 0.7rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 2px solid rgba(18, 67, 230, 0.5);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 700;
  cursor: pointer;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 10px;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}
.sidebar-logo {
  margin-left: 7px;
  margin-top: 3px;
  margin-bottom: 3px;
  height: 55px;
  width: auto;
  object-fit: contain;
}

.brand-text {
  color: #2858dc;
  font-size: 1.3rem;
  font-weight: 700;
  letter-spacing: 0.6px;
}

.toggle-btn {
  background: rgba(45, 18, 200, 0.2);
  border: none;
  color: rgb(8, 23, 228);
  width: 35px;
  height: 35px;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
  margin-right: 15px;
}

.toggle-btn:hover {
  background: rgba(4, 7, 106, 0.3);
}

.sidebar-nav {
  padding: 1rem 0;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 0.1rem 1rem;
  margin-bottom: 0.7rem;
  margin-right: 10px;
  margin-left: 10px;
  color: rgb(254, 254, 255);
  text-decoration: none;
  transition: background 0.2s;
  gap: 1rem;
  background: rgba(203, 214, 237, 0.2);
  border-radius: 12px;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
  font-weight: 600;
}

.nav-item:hover {
  background: rgba(160, 174, 230, 0.5);
}

.nav-item.active {
  background: rgba(255, 255, 255, 0.9);
  color: #2858dc;
  border-left: 4px solid rgb(0, 4, 241);
}

.nav-item .icon {
  font-size: 2rem;
  min-width: 24px;
  
}

.sidebar.collapsed .nav-item {
  justify-content: center;
  padding: 0.9rem;
}

.sidebar.collapsed .nav-item span {
  display: none;
}

/* Main Container */
.main-container {
  flex: 1;
  margin-left: 260px;
  transition: margin-left 0.3s ease;
  display: flex;
  flex-direction: column;
}

.sidebar.collapsed + .main-container {
  margin-left: 70px;
}

/* Navbar Styles */
.navbar {
  background: #2858dc;
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
  position: sticky;
  top: 0;
  z-index: 100;
}

.navbar-left .page-title {
  font-size: 1.5rem;
  color: #ffffff;
  margin: 0;
}

.navbar-right {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

/* Search Box */
.search-box {
  position: relative;
  width: 300px;
}

.search-box input {
  width: 100%;
  padding: 0.6rem 2.5rem 0.6rem 1rem;
  border: 1px solid #ddd;
  border-radius: 20px;
  outline: none;
  transition: border-color 0.2s;
}

.search-box input:focus {
  border-color: #667eea;
}

.search-box .icon {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  color: #999;
}

/* Navbar Items */
.navbar-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: rgb(84, 98, 222);
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 6px;
  transition: background 0.2s;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}

.navbar-item:hover {
  background: #2745bd;
}

.navbar-item .icon {
  font-size: 1.3rem;
}

.badge {
  position: absolute;
  top: 0;
  right: 0;
  background: #e74c3c;
  color: white;
  font-size: 0.7rem;
  padding: 0.15rem 0.4rem;
  border-radius: 10px;
  font-weight: bold;
}

/* Profile Avatar */

.profile-avatar {
  width: 35px;
  height: 35px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 0.9rem;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}

.profile-name {
  font-weight: 500;
  color: #fefeff;

}

/* Dropdown Menus */
.dropdown-menu {
  position: absolute;
  top: calc(100% + 0.5rem);
  right: 0;
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  min-width: 250px;
  z-index: 1000;
}

.dropdown-header {
  padding: 1rem;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dropdown-header h4 {
  margin: 0;
  font-size: 1rem;
  color: #2c3e50;
}

.text-btn {
  background: none;
  border: none;
  color: #667eea;
  cursor: pointer;
  font-size: 0.85rem;
}

.text-btn:hover {
  text-decoration: underline;
}

/* Notifications */
.notifications-list {
  max-height: 400px;
  overflow-y: auto;
}

.notification-item {
  padding: 1rem;
  border-bottom: 1px solid #eee;
  cursor: pointer;
  transition: background 0.2s;
}

.notification-item:hover {
  background: #f8f9fa;
}

.notification-item.unread {
  background: #f0f4ff;
}

.notif-message {
  margin: 0 0 0.3rem 0;
  color: #2c3e50;
  font-size: 0.9rem;
}

.notif-time {
  font-size: 0.8rem;
  color: #999;
}

.no-notifications {
  padding: 2rem;
  text-align: center;
  color: #999;
}

/* Profile Menu */
.dropdown-item {
  display: flex;
  align-items: center;
  gap: 0.8rem;
  padding: 0.8rem 1rem;
  color: #2c3e50;
  text-decoration: none;
  transition: background 0.2s;
  border: none;
  background: none;
  width: 100%;
  text-align: left;
  cursor: pointer;
}

.dropdown-item:hover {
  background: #f8f9fa;
}

.dropdown-divider {
  height: 1px;
  background: #eee;
  margin: 0.5rem 0;
}

.logout-btn {
  color: #e74c3c;
}

/* Content Area */
.content {
  flex: 1;
  padding: 2rem;
}

/* Responsive */
@media (max-width: 768px) {
  .sidebar {
    width: 70px;
  }
  
  .sidebar .nav-item span {
    display: none;
  }
  
  .main-container {
    margin-left: 70px;
  }
  
  .search-box {
    width: 200px;
  }
  
  .profile-name {
    display: none;
  }
}

/* Toast (Popup Cards) */
.toast-container {
  position: fixed;
  top: 90px;
  right: 20px;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  z-index: 3000;
  width: 360px;
  max-width: calc(100vw - 40px);
}

.toast-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.18);
  border: 1px solid rgba(0, 0, 0, 0.08);
  padding: 0.9rem 1rem;
  display: grid;
  grid-template-columns: 28px 1fr 28px;
  align-items: start;
  gap: 0.75rem;
}

.toast-icon {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  color: white;
}

.toast-title {
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 0.15rem;
}

.toast-message {
  color: #4b5563;
  font-size: 0.95rem;
  line-height: 1.35;
  word-break: break-word;
}

.toast-close {
  background: transparent;
  border: none;
  cursor: pointer;
  color: #6b7280;
  font-size: 1rem;
  padding: 0.25rem;
  border-radius: 8px;
}
.toast-close:hover {
  background: #f3f4f6;
}

.toast-success .toast-icon { background: #10b981; }
.toast-error .toast-icon { background: #ef4444; }
.toast-warning .toast-icon { background: #f59e0b; }
.toast-info .toast-icon { background: #3b82f6; }

/* Confirm Dialog (Popup Card) */
.confirm-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 3500;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}

.confirm-card {
  background: white;
  border-radius: 14px;
  width: 520px;
  max-width: 100%;
  box-shadow: 0 16px 42px rgba(0, 0, 0, 0.25);
  border: 1px solid rgba(0, 0, 0, 0.08);
  padding: 1.25rem;
}

.confirm-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.75rem;
}

.confirm-title {
  font-size: 1.1rem;
  font-weight: 800;
  color: #2c3e50;
}

.confirm-close {
  background: transparent;
  border: none;
  cursor: pointer;
  color: #6b7280;
  font-size: 1.1rem;
  padding: 0.25rem;
  border-radius: 8px;
}
.confirm-close:hover {
  background: #f3f4f6;
}

.confirm-message {
  color: #374151;
  line-height: 1.5;
  margin-bottom: 1.1rem;
  white-space: pre-wrap;
}

.confirm-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

/* Minimal button styles for confirm actions (reuse page buttons if available) */
.btn.btn-danger {
  background: #ef4444;
  color: white;
}
.btn.btn-danger:hover {
  background: #dc2626;
}
</style>
