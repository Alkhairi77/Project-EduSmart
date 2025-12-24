<template>
  <div class="landing-page">
    <!-- Navigation -->
    <nav class="navbar">
      <div class="nav-container">
        <div class="logo">
          <img src="@/assets/images/logo1.png" alt="EduSmart Logo" class="logo-img">
          <span class="logo-text">EduSmart</span>
        </div>
        <div class="nav-menu">
          <a href="#beranda" class="nav-link">Beranda</a>
          <a href="#features" class="nav-link">Fitur</a>
          <a href="#subtests" class="nav-link">Paket Soal</a>
          <a href="#about" class="nav-link">Tentang Kami</a>
        </div>
        <div class="nav-actions">
          <router-link to="/register" class="btn btn-primary-outline">Daftar</router-link>
          <router-link to="/login" class="btn btn-primary">Masuk</router-link>
        </div>
      </div>
    </nav>

    <!-- Hero Section -->
    <section id="beranda" class="hero-section">
      <div class="hero-content">
        <h1 class="hero-title">Persiapan UTBK Lebih<br/>Efektif dengan EduSmart</h1>
        <p class="hero-subtitle">Raih impian masuk perguruan tinggi favorit dengan simulasi UTBK yang lengkap dan akurat. EduSmart hadir untuk membantumu mempersiapkan diri secara optimal.</p>
        <router-link to="/register" class="btn btn-lg btn-primary">Mulai Simulasi</router-link>
      </div>
      <div class="hero-image">
        <img src="@/assets/images/belajar.jpg" alt="Hero Image" />
      </div>
    </section>

    <!-- Features Section -->
    <section id="features" class="features-section">
      <div class="section-header">
        <h2>Fitur Unggulan EduSmart</h2>
        <p>EduSmart menyediakan berbagai fitur yang dirancang khusus untuk membantumu meraih hasil terbaik dalam UTBK.</p>
      </div>
      <div class="features-grid">
        <div class="feature-card">
          <div class="feature-icon">📄</div>
          <h3>Soal dan Subtest Lengkap</h3>
          <p>Ribuan soal dengan berbagai tingkat kesulitan, mencakup seluruh subtest UTBK terbaru.</p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">📊</div>
          <h3>Lihat Hasil dan Perangkingan</h3>
          <p>Analisis detail hasil simulasi, perbandingan dengan peserta lain, dan prediksi peluang lolos.</p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">⏱️</div>
          <h3>Timer Realtime</h3>
          <p>Simulasi dengan waktu pengerjaan yang sama persis dengan UTBK sebenarnya.</p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">🔒</div>
          <h3>Keamanan Data Terjamin</h3>
          <p>Data pribadi dan hasil analisis dijamin keamannya.</p>
        </div>
      </div>
    </section>

    <!-- Subtests Section -->
    <section id="subtests" class="subtests-section">
      <div class="section-header">
        <h2>Subtest yang Tersedia</h2>
      </div>
      <div class="subtests-grid">
        <div class="subtest-card">
          <div class="subtest-icon">📋</div>
          <h3>Tes Kemampuan Akademik (TKA)</h3>
          <p>Matematika, Fisika, Kimia, dan Biologi</p>
        </div>
        <div class="subtest-card">
          <div class="subtest-icon">🧠</div>
          <h3>Tes Potensi Skolastik (TPS)</h3>
          <p>Penalaran Umum, Penalaran Kuantitatif, dan Pemahaman Bacaan</p>
        </div>
        <div class="subtest-card">
          <div class="subtest-icon">📚</div>
          <h3>Literasi dan Bahasa</h3>
          <p>Pemahaman bacaan dan pengetahuan bahasa yang mendalam</p>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="cta-section">
      <div class="cta-content">
        <h2>Siapkan Dirimu, Raih Mimpimu!</h2>
        <p>Jangan tunda lagi, mulai simulasi UTBK sekarang dan tingkatkan peluangmu untuk lolos ke perguruan tinggi impian.</p>
        <router-link to="/register" class="btn btn-lg btn-primary">Mulai Simulasi Sekarang</router-link>
      </div>
    </section>

    <!-- Footer -->
    <footer class="footer">
      <div class="footer-content">
        <div class="footer-links">
          <a href="#" class="footer-link">Kebijakan Privasi</a>
          <a href="#" class="footer-link">Syarat dan Ketentuan</a>
          <a href="#" class="footer-link">Hubungi Kami</a>
        </div>
        <p class="footer-copyright">© 2024 EduSmart. All rights reserved.</p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { onMounted } from 'vue'

const router = useRouter()
const authStore = useAuthStore()

// Redirect if user is already logged in
onMounted(() => {
  if (authStore.isAuthenticated) {
    router.push('/')
  }
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.landing-page {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  color: #333;
  background: #ffffff;
}

/* Navigation */
.navbar {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-size: 1.3rem;
  font-weight: 700;
}

.logo-img {
  height: 50px;
  width: auto;
  object-fit: contain;
}

.logo-text {
  background: linear-gradient(135deg, #0066ff 0%, #0052cc 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.nav-menu {
  display: flex;
  gap: 2rem;
}

.nav-link {
  text-decoration: none;
  color: #555;
  font-weight: 500;
  transition: color 0.3s;
}

.nav-link:hover {
  color: #0066ff;
}

.nav-actions {
  display: flex;
  gap: 1rem;
}

.btn {
  text-decoration: none;
  padding: 0.5rem 1.25rem;
  border-radius: 4px;
  font-weight: 600;
  font-size: 0.95rem;
  transition: all 0.3s;
  display: inline-block;
  border: none;
  cursor: pointer;
}

.btn-primary {
  background: #0066ff;
  color: white;
}

.btn-primary:hover {
  background: #0052cc;
  transform: translateY(-2px);
}

.btn-primary-outline {
  background: transparent;
  color: #0066ff;
  border: 2px solid #0066ff;
}

.btn-primary-outline:hover {
  background: #f0f7ff;
}

.btn-lg {
  padding: 0.75rem 2.5rem;
  font-size: 1rem;
}

/* Hero Section */
.hero-section {
  max-width: 1200px;
  margin: 0 auto;
  padding: 4rem 2rem;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4rem;
  align-items: center;
}

.hero-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.hero-title {
  font-size: 3rem;
  font-weight: 700;
  line-height: 1.2;
  color: #1a1a1a;
}

.hero-subtitle {
  font-size: 1.125rem;
  color: #666;
  line-height: 1.6;
}

.hero-image {
  position: relative;
  height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
}

.hero-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
}

.plant-decoration {
  display: none;
}

.plant-decoration::before {
  display: none;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}

/* Features Section */
.features-section {
  background: #f8fafb;
  padding: 5rem 2rem;
}

.section-header {
  max-width: 800px;
  margin: 0 auto 3rem;
  text-align: center;
}

.section-header h2 {
  font-size: 2.25rem;
  font-weight: 700;
  margin-bottom: 1rem;
  color: #1a1a1a;
}

.section-header p {
  font-size: 1.125rem;
  color: #666;
  line-height: 1.6;
}

.features-grid {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
}

.feature-card {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: transform 0.3s, box-shadow 0.3s;
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.feature-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.feature-card h3 {
  font-size: 1.25rem;
  margin-bottom: 0.75rem;
  color: #1a1a1a;
}

.feature-card p {
  color: #666;
  line-height: 1.6;
  font-size: 0.95rem;
}

/* Subtests Section */
.subtests-section {
  max-width: 1200px;
  margin: 0 auto;
  padding: 5rem 2rem;
}

.subtests-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 2rem;
  margin-top: 3rem;
}

.subtest-card {
  background: white;
  border: 2px solid #e0e0e0;
  padding: 2rem;
  border-radius: 8px;
  text-align: center;
  transition: all 0.3s;
}

.subtest-card:hover {
  border-color: #0066ff;
  box-shadow: 0 8px 24px rgba(0, 102, 255, 0.15);
  transform: translateY(-4px);
}

.subtest-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.subtest-card h3 {
  font-size: 1.25rem;
  margin-bottom: 0.5rem;
  color: #1a1a1a;
}

.subtest-card p {
  color: #666;
  font-size: 0.95rem;
  line-height: 1.5;
}

/* CTA Section */
.cta-section {
  background: linear-gradient(135deg, #0066ff 0%, #0052cc 100%);
  color: white;
  padding: 5rem 2rem;
  text-align: center;
}

.cta-content {
  max-width: 700px;
  margin: 0 auto;
}

.cta-content h2 {
  font-size: 2.25rem;
  font-weight: 700;
  margin-bottom: 1rem;
}

.cta-content p {
  font-size: 1.125rem;
  margin-bottom: 2rem;
  line-height: 1.6;
  opacity: 0.95;
}

.cta-section .btn-primary {
  background: white;
  color: #0066ff;
}

.cta-section .btn-primary:hover {
  background: #f0f7ff;
}

/* Footer */
.footer {
  background: #1a1a1a;
  color: #999;
  padding: 2rem;
  text-align: center;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
}

.footer-links {
  margin-bottom: 1rem;
  display: flex;
  justify-content: center;
  gap: 2rem;
  flex-wrap: wrap;
}

.footer-link {
  color: #999;
  text-decoration: none;
  transition: color 0.3s;
}

.footer-link:hover {
  color: #fff;
}

.footer-copyright {
  font-size: 0.9rem;
  color: #666;
}

/* Responsive */
@media (max-width: 768px) {
  .nav-menu {
    display: none;
  }

  .hero-section {
    grid-template-columns: 1fr;
    padding: 2rem 1rem;
    gap: 2rem;
  }

  .hero-title {
    font-size: 2rem;
  }

  .hero-subtitle {
    font-size: 1rem;
  }

  .hero-image {
    height: 250px;
  }

  .features-grid {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }

  .subtests-grid {
    grid-template-columns: 1fr;
  }

  .section-header h2 {
    font-size: 1.75rem;
  }

  .cta-content h2 {
    font-size: 1.75rem;
  }

  .nav-container {
    flex-wrap: wrap;
    gap: 1rem;
  }

  .footer-links {
    flex-direction: column;
    gap: 0.5rem;
  }
}
</style>
