<template>
  <div class="admin-layout">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <img v-if="!sidebarCollapsed" src="@/assets/images/logo1.png" alt="EduSmart Logo" class="sidebar-logo">
        <button @click="toggleSidebar" class="toggle-btn">
          <i class="icon">{{ sidebarCollapsed ? '☰' : '✕' }}</i>
        </button>
      </div>
      
      <nav class="sidebar-nav">
        <router-link to="/admin" class="nav-item" active-class="active">
          <i class="icon">🏠</i>
          <span v-if="!sidebarCollapsed">Beranda</span>
        </router-link>
        
        <router-link to="/admin/questions" class="nav-item" active-class="active">
          <i class="icon">❓</i>
          <span v-if="!sidebarCollapsed">Soal</span>
        </router-link>
        
        <router-link to="/admin/subtests" class="nav-item" active-class="active">
          <i class="icon">📝</i>
          <span v-if="!sidebarCollapsed">Subtest</span>
        </router-link>
        
        <router-link to="/admin/exams" class="nav-item" active-class="active">
          <i class="icon">📋</i>
          <span v-if="!sidebarCollapsed">Ujian</span>
        </router-link>
        
        <router-link to="/admin/results" class="nav-item" active-class="active">
          <i class="icon">📊</i>
          <span v-if="!sidebarCollapsed">Hasil</span>
        </router-link>
        
        <router-link to="/admin/irt" class="nav-item" active-class="active">
          <i class="icon">📈</i>
          <span v-if="!sidebarCollapsed">IRT Analysis</span>
        </router-link>
        
        <router-link to="/admin/students" class="nav-item" active-class="active">
          <i class="icon">👥</i>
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
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'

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
  background: linear-gradient(135deg, #ffffff 0%, #ffffff 100%);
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
  padding: 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 2px solid rgba(18, 67, 230, 0.5);
}

.sidebar-logo {
  height: 45px;
  width: auto;
  object-fit: contain;
  filter: brightness(1.3) drop-shadow(0 2px 4px rgba(0,0,0,0.2));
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
  padding: 0.2rem 1.5rem;
  margin-bottom: 0.7rem;
  margin-right: 10px;
  margin-left: 10px;
  color: rgb(12, 26, 155);
  text-decoration: none;
  transition: background 0.2s;
  gap: 1rem;
  background: rgba(112, 153, 234, 0.2);
  border-radius: 12px;
}

.nav-item:hover {
  background: rgba(160, 174, 230, 0.5);
}

.nav-item.active {
  background: rgba(152, 169, 237, 0.9);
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
  background: white;
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  z-index: 100;
}

.navbar-left .page-title {
  font-size: 1.5rem;
  color: #2c3e50;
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
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 6px;
  transition: background 0.2s;
}

.navbar-item:hover {
  background: #f5f6fa;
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
}

.profile-name {
  font-weight: 500;
  color: #2c3e50;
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
</style>
