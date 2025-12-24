from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Subtest(models.Model):
    """Subtes untuk membagi ujian menjadi beberapa tahapan"""
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text='Nama subtes (contoh: Penalaran Umum, Literasi Bahasa Inggris, Pemahaman Bacaan)'
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text='Deskripsi subtes'
    )
    
    duration_minutes = models.PositiveIntegerField(
        help_text='Durasi subtes dalam menit'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text='Apakah subtes aktif'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Subtes'
        verbose_name_plural = 'Subtes'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.duration_minutes} menit)"


class Exam(models.Model):
    """Ujian utama"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('scheduled', 'Terjadwal'),
        ('active', 'Aktif'),
        ('completed', 'Selesai'),
        ('cancelled', 'Dibatalkan'),
    ]
    
    name = models.CharField(
        max_length=200,
        help_text='Nama ujian'
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text='Deskripsi ujian'
    )
    
    subtests = models.ManyToManyField(
        Subtest,
        related_name='exams',
        help_text='Subtes yang akan diujikan'
    )
    
    # Total duration akan dihitung dari subtests yang dipilih
    total_duration_minutes = models.PositiveIntegerField(
        default=0,
        help_text='Total durasi ujian dalam menit'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        help_text='Status ujian'
    )
    
    # Waktu ujian
    start_time = models.DateTimeField(
        help_text='Waktu mulai ujian'
    )
    
    end_time = models.DateTimeField(
        help_text='Waktu selesai ujian'
    )
    
    # Pengaturan ujian
    max_attempts = models.PositiveIntegerField(
        default=1,
        help_text='Maksimal percobaan ujian'
    )
    
    is_randomized = models.BooleanField(
        default=True,
        help_text='Apakah urutan soal diacak'
    )
    
    show_correct_answer = models.BooleanField(
        default=False,
        help_text='Apakah jawaban benar ditampilkan setelah ujian'
    )
    
    # Peserta ujian
    participants = models.ManyToManyField(
        'accounts.User',
        through='ExamParticipation',
        related_name='exams',
        help_text='Peserta ujian'
    )
    
    # Metadata
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_exams',
        help_text='Admin yang membuat ujian'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Ujian'
        verbose_name_plural = 'Ujian'
        ordering = ['-start_time']
    
    def __str__(self):
        subtests_names = ", ".join([subtest.name for subtest in self.subtests.all()])
        return f"{self.name} - {subtests_names}"
    
    def recalculate_total_duration(self) -> None:
        """Hitung ulang total durasi berdasarkan subtests terpilih."""
        total = self.subtests.aggregate(total=models.Sum('duration_minutes'))['total'] or 0
        if self.total_duration_minutes != total:
            self.total_duration_minutes = total
            # Hindari loop save m2m; panggil save(update_fields=...) saja
            super().save(update_fields=['total_duration_minutes'])
    
    @property
    def is_active(self):
        now = timezone.now()
        return (self.status == 'active' and 
                self.start_time <= now <= self.end_time)
    
    @property
    def is_upcoming(self):
        now = timezone.now()
        return (self.status == 'scheduled' and 
                self.start_time > now)
    
    @property
    def is_past(self):
        now = timezone.now()
        return self.end_time < now


class ExamParticipation(models.Model):
    """Partisipasi siswa dalam ujian"""
    
    STATUS_CHOICES = [
        ('registered', 'Terdaftar'),
        ('started', 'Dimulai'),
        ('completed', 'Selesai'),
        ('abandoned', 'Ditinggalkan'),
    ]
    
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='participations'
    )
    
    student = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='exam_participations'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='registered',
        help_text='Status partisipasi'
    )
    
    started_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text='Waktu mulai mengerjakan'
    )
    
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text='Waktu selesai mengerjakan'
    )
    
    time_spent_minutes = models.PositiveIntegerField(
        default=0,
        help_text='Waktu yang dihabiskan (menit)'
    )
    
    attempt_number = models.PositiveIntegerField(
        default=1,
        help_text='Percobaan keberapa'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Partisipasi Ujian'
        verbose_name_plural = 'Partisipasi Ujian'
        unique_together = ['exam', 'student', 'attempt_number']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.get_full_name()} - {self.exam.name}"
