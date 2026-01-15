<template>
  <div id="app">
    <!-- Navbar hanya untuk student dan non-admin -->
    <nav class="navbar" v-if="!isAdminRoute && !isLoginPage">
      <div class="navbar-brand">
        <img src="@/assets/images/logo1.png" alt="EduSmart Logo" class="navbar-logo">
        <span class="brand-text">EduSmart</span>
      </div>
      
      <div class="navbar-center">
        <!-- Search -->
        <div class="search-container">
          <input type="text" placeholder="Cari ujian..." class="search-input" v-model="searchQuery">
          <i class="search-icon">🔍</i>
        </div>
        <router-link to="/dashboard" class="nav-link">
          <i class="icon">🏠</i>
          <span>Beranda</span>
        </router-link>
        <router-link to="/student-exams" class="nav-link" v-if="userStore.isStudent">
          <i class="icon">📝</i>
          <span>Ujian</span>
        </router-link>
        <router-link to="/results" class="nav-link" v-if="userStore.isStudent">
          <i class="icon">📊</i>
          <span>Hasil</span>
        </router-link>
      </div>
      
      <div class="navbar-right">
        
        
        <!-- Notifications -->
        <div class="nav-icon-btn" @click="toggleNotifications" v-if="userStore.isStudent">
          <i class="icon">🔔</i>
          <span class="badge" v-if="unreadCount > 0">{{ unreadCount }}</span>
          
          <div v-if="showNotifications" class="dropdown notifications-dropdown" @click.stop>
            <div class="dropdown-header">
              <h4>Notifikasi</h4>
              <button class="text-btn" @click="markAllRead">Tandai dibaca</button>
            </div>
            <div class="dropdown-body">
              <div class="notif-item" v-for="notif in notifications" :key="notif.id" :class="{unread: !notif.read}">
                <div class="notif-icon">{{ notif.icon }}</div>
                <div class="notif-content">
                  <p>{{ notif.message }}</p>
                  <span class="notif-time">{{ notif.time }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Profile -->
        <div class="profile-container" @click="toggleProfile" v-if="userStore.isStudent">
          <div class="profile-avatar">
            {{ userInitials }}
          </div>
          <span class="profile-name">{{ userName }}</span>
          <i class="icon">▼</i>
          
          <div v-if="showProfile" class="dropdown profile-dropdown" @click.stop>
            <div class="profile-info">
              <div class="profile-avatar-large">
                {{ userInitials }}
              </div>
              <h4>{{ userName }}</h4>
              <p>{{ userEmail }}</p>
            </div>
            <div class="dropdown-divider"></div>
            <router-link to="/profile" class="dropdown-item">
              <i class="icon">👤</i>
              <span>Profil Saya</span>
            </router-link>
            <router-link to="/settings" class="dropdown-item">
              <i class="icon">⚙️</i>
              <span>Pengaturan</span>
            </router-link>
            <div class="dropdown-divider"></div>
            <button @click="logout" class="dropdown-item logout-item">
              <i class="icon">🚪</i>
              <span>Keluar</span>
            </button>
          </div>
        </div>
        
        <!-- Logout for non-student -->
        <button @click="logout" class="btn-logout" v-else>
          <i class="icon">🚪</i>
          <span>Logout</span>
        </button>
      </div>
    </nav>
    
    <main class="main-content" :class="{ 'with-navbar': !isAdminRoute && !isLoginPage }">
      <router-view />
    </main>

    <!-- Global toast + confirm for non-admin (student) pages -->
    <div v-if="!isAdminRoute" class="toast-container" aria-live="polite" aria-relevant="additions removals">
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

    <div v-if="!isAdminRoute && confirmState.open" class="confirm-overlay" @click="resolveConfirm(false)">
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
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from './stores/user'
import { useAdminNotifications } from './utils/adminNotifications'

const router = useRouter()
const userStore = useUserStore()

const {
  toasts,
  confirmState,
  resolveConfirm,
  removeToast,
  toastIcon
} = useAdminNotifications()

const searchQuery = ref('')
const showNotifications = ref(false)
const showProfile = ref(false)

const notifications = ref([
  { id: 1, icon: '📝', message: 'Ujian Matematika akan dimulai dalam 2 hari', time: '5 menit lalu', read: false },
  { id: 2, icon: '✅', message: 'Hasil ujian Fisika sudah tersedia', time: '1 jam lalu', read: false },
  { id: 3, icon: '📊', message: 'Anda naik ke peringkat 5', time: '3 jam lalu', read: true },
])

const unreadCount = computed(() => notifications.value.filter(n => !n.read).length)

const userName = computed(() => {
  const user = userStore.user
  return user?.first_name || user?.username || 'User'
})

const userEmail = computed(() => userStore.user?.email || '')

const userInitials = computed(() => {
  const user = userStore.user
  if (user?.first_name && user?.last_name) {
    return `${user.first_name[0]}${user.last_name[0]}`.toUpperCase()
  }
  return (user?.username?.[0] || 'U').toUpperCase()
})

const isLoginPage = computed(() => {
  return router.currentRoute.value.path === '/' ||
         router.currentRoute.value.path === '/login' || 
         router.currentRoute.value.path === '/register'
})

const isAdminRoute = computed(() => {
  return router.currentRoute.value.path.startsWith('/admin') || 
         (userStore.isAdmin && router.currentRoute.value.path === '/')
})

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

const handleClickOutside = (event) => {
  if (!event.target.closest('.nav-icon-btn') && !event.target.closest('.notifications-dropdown')) {
    showNotifications.value = false
  }
  if (!event.target.closest('.profile-container') && !event.target.closest('.profile-dropdown')) {
    showProfile.value = false
  }
}

const logout = () => {
  userStore.logout()
  router.push('/')
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.navbar {
  background: #2858dc;
  color: white;
  padding: 1rem 2rem;
  display: flex;
  
  justify-content: end;
  align-items: center;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
  position: sticky;
  top: 0;
  z-index: 1000;
  backdrop-filter: blur(10px);
}

.navbar-brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-weight: 700;
  cursor: pointer;
  background: rgba(255, 255, 255, 0.9);
  margin-right: 75px;
  border-radius: 10px;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
  
}

.navbar-logo {
  margin-right: 20px;
  margin-left: 7px;
  margin-top: 3px;
  margin-bottom: 3px;
  height: 55px;
  width: auto;
  object-fit: contain;
  
  
}

.brand-text {
  color: #2858dc;
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: 0.6px;
  margin-right: 30px;
  
}

.navbar-center {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  margin-right: 0.8rem;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: rgb(255, 255, 255);
  text-decoration: none;
  padding: 0.6rem 1rem;
  border-radius: 8px;
  transition: all 0.3s;
  border: none;
  background: rgba(102, 126, 234, 0.7);
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 600;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}

.nav-link:hover {
  background: rgb(82, 72, 223);
  transform: translateY(-2px);
  border: 1px solid rgba(255,255,255,0.7);
}

.nav-link.router-link-active {
  background: rgba(251, 251, 254, 0.9);
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
  color: #2858dc;
}

.nav-link .icon {
  font-size: 1.1rem;
}

.navbar-right {
  display: flex;
  align-items: center;
  gap: 1rem;
}

/* Search */
.search-container {
  position: relative;
  display: flex;
  align-items: center;
}

.search-input {
  padding: 0.6rem 2.5rem 0.6rem 1rem;
  border: none;
  border-radius: 20px;
  background: rgba(213, 216, 231, 0.2);
  color: rgb(255, 255, 255);
  width: 300px;
  transition: all 0.3s;
  outline: none;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}

.search-input::placeholder {
  color: rgba(242, 228, 228, 0.8);
}

.search-input:focus {
  width: 250px;
  background: rgba(42, 82, 241,0.3);
}

.search-icon {
  position: absolute;
  right: 1rem;
  color: rgba(255,255,255,0.8);
  pointer-events: none;
}

/* Notification Button */
.nav-icon-btn {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(204, 207, 230, 0.3);
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}

.nav-icon-btn:hover {
  background: rgba(18, 9, 201, 0.5);
  transform: scale(1.1);
}

.nav-icon-btn .icon {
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

/* Profile */
.profile-container {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 1rem;
  border-radius: 25px;
  background: rgb(84, 98, 222);
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 2px 4px 8px rgba(0,0,0,0.3);
}

.profile-container:hover {
  background: rgb(37, 8, 151);
}

.profile-avatar {
  width: 35px;
  height: 35px;
  border-radius: 50%;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: rgb(253, 253, 253);
  font-weight: bold;
  font-size: 0.9rem;
}

.profile-name {
  color: rgb(255, 255, 255);
  font-weight: 500;
  font-size: 0.95rem;
}

.profile-container .icon {
  color: rgb(255, 255, 255);
  font-size: 0.7rem;
}

/* Dropdowns */
.dropdown {
  position: absolute;
  top: calc(100% + 0.5rem);
  right: 0;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.15);
  min-width: 280px;
  overflow: hidden;
  z-index: 1001;
  animation: dropdownFade 0.2s ease-out;
}

@keyframes dropdownFade {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.dropdown-header {
  padding: 1rem;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dropdown-header h4 {
  margin: 0;
  color: #2c3e50;
  font-size: 1rem;
}

.text-btn {
  background: none;
  border: none;
  color: #667eea;
  cursor: pointer;
  font-size: 0.85rem;
  font-weight: 500;
}

.text-btn:hover {
  text-decoration: underline;
}

/* Notifications Dropdown */
.notifications-dropdown {
  max-width: 350px;
}

.dropdown-body {
  max-height: 400px;
  overflow-y: auto;
}

.notif-item {
  display: flex;
  gap: 1rem;
  padding: 1rem;
  border-bottom: 1px solid #f0f0f0;
  transition: background 0.2s;
  cursor: pointer;
}

.notif-item:hover {
  background: #f8f9fa;
}

.notif-item.unread {
  background: #e3f2fd;
}

.notif-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.notif-content {
  flex: 1;
}

.notif-content p {
  margin: 0 0 0.3rem 0;
  color: #2c3e50;
  font-size: 0.9rem;
  line-height: 1.4;
}

.notif-time {
  color: #999;
  font-size: 0.8rem;
}

/* Profile Dropdown */
.profile-info {
  padding: 1.5rem;
  text-align: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.profile-avatar-large {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: rgba(255,255,255,0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 1.5rem;
  margin: 0 auto 1rem;
}

.profile-info h4 {
  margin: 0 0 0.3rem 0;
  font-size: 1.1rem;
}

.profile-info p {
  margin: 0;
  opacity: 0.9;
  font-size: 0.85rem;
}

.dropdown-divider {
  height: 1px;
  background: #f0f0f0;
  margin: 0.5rem 0;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.85rem 1rem;
  color: #2c3e50;
  text-decoration: none;
  transition: background 0.2s;
  border: none;
  background: none;
  width: 100%;
  text-align: left;
  cursor: pointer;
  font-size: 0.95rem;
}

.dropdown-item:hover {
  background: #f8f9fa;
}

.dropdown-item .icon {
  font-size: 1.1rem;
}

.logout-item {
  color: #e74c3c;
}

.btn-logout {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.6rem 1.2rem;
  background: rgba(231, 76, 60, 0.9);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 500;
  transition: all 0.3s;
}

.btn-logout:hover {
  background: #c0392b;
  transform: translateY(-2px);
}

.main-content {
  min-height: 100vh;
  padding: 0;
  background: #f5f6fa;
}

.main-content.with-navbar {
  min-height: calc(100vh - 73px);
  padding: 0;
}

/* Toast + confirm styles (student area) */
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

.btn.btn-danger {
  background: #ef4444;
  color: white;
}
.btn.btn-danger:hover {
  background: #dc2626;
}

/* Responsive */
@media (max-width: 768px) {
  .navbar {
    padding: 0.75rem 1rem;
  }
  
  .navbar-center {
    display: none;
  }
  
  .search-input {
    width: 150px;
  }
  
  .search-input:focus {
    width: 180px;
  }
  
  .profile-name {
    display: none;
  }
  
  .brand-text {
    font-size: 1.1rem;
  }
}
</style>
