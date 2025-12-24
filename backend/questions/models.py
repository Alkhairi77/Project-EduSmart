from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Question(models.Model):
    """Model untuk soal UTBK"""
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Mudah'),
        ('medium', 'Sedang'),
        ('hard', 'Sulit'),
    ]
    
    QUESTION_TYPE_CHOICES = [
        ('multiple_choice', 'Pilihan Ganda'),
        ('essay', 'Esai'),
    ]
    
    subtest = models.ForeignKey(
        'exams.Subtest',
        on_delete=models.CASCADE,
        related_name='questions',
        help_text='Subtest soal'
    )
    
    question_text = models.TextField(
        help_text='Teks pertanyaan'
    )
    
    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPE_CHOICES,
        default='multiple_choice',
        help_text='Tipe soal'
    )
    
    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
        default='medium',
        help_text='Tingkat kesulitan soal'
    )
    
    # IRT Parameters
    discrimination = models.FloatField(
        default=1.0,
        help_text='Parameter diskriminasi (a) dalam IRT'
    )
    
    difficulty_irt = models.FloatField(
        default=0.0,
        help_text='Parameter kesulitan (b) dalam IRT'
    )
    
    guessing = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text='Parameter tebakan (c) dalam IRT'
    )
    
    # Metadata
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text='Admin yang membuat soal'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text='Apakah soal aktif digunakan'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Soal'
        verbose_name_plural = 'Soal'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subtest.name} - {self.question_text[:50]}..."


class Choice(models.Model):
    """Pilihan jawaban untuk soal pilihan ganda"""
    
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='choices',
        help_text='Soal yang memiliki pilihan ini'
    )
    
    choice_text = models.CharField(
        max_length=500,
        help_text='Teks pilihan jawaban'
    )

    image = models.ImageField(
        upload_to='choice_images/',
        null=True,
        blank=True,
        help_text='Gambar untuk pilihan (opsional)'
    )
    
    is_correct = models.BooleanField(
        default=False,
        help_text='Apakah pilihan ini benar'
    )
    
    order = models.PositiveIntegerField(
        default=1,
        help_text='Urutan pilihan (A, B, C, D, E)'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Pilihan Jawaban'
        verbose_name_plural = 'Pilihan Jawaban'
        ordering = ['question', 'order']
        unique_together = ['question', 'order']
    
    def __str__(self):
        return f"{self.question.subtest.name} - {self.choice_text[:30]}..."


class QuestionImage(models.Model):
    """Gambar untuk soal"""
    
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='images',
        help_text='Soal yang memiliki gambar ini'
    )
    
    image = models.ImageField(
        upload_to='question_images/',
        help_text='File gambar'
    )
    
    caption = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text='Keterangan gambar'
    )
    
    order = models.PositiveIntegerField(
        default=1,
        help_text='Urutan gambar'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Gambar Soal'
        verbose_name_plural = 'Gambar Soal'
        ordering = ['question', 'order']
    
    def __str__(self):
        return f"{self.question.subtest.name} - {self.caption or 'Gambar'}"


class QuestionImportLog(models.Model):
    """Log untuk import soal dari Excel"""
    
    STATUS_CHOICES = [
        ('processing', 'Sedang Diproses'),
        ('success', 'Berhasil'),
        ('failed', 'Gagal'),
    ]
    
    file_name = models.CharField(
        max_length=255,
        help_text='Nama file Excel yang diimport'
    )
    
    file_path = models.CharField(
        max_length=500,
        help_text='Path file Excel'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='processing',
        help_text='Status import'
    )
    
    total_rows = models.PositiveIntegerField(
        default=0,
        help_text='Total baris dalam file'
    )
    
    success_count = models.PositiveIntegerField(
        default=0,
        help_text='Jumlah soal berhasil diimport'
    )
    
    error_count = models.PositiveIntegerField(
        default=0,
        help_text='Jumlah error saat import'
    )
    
    error_log = models.TextField(
        blank=True,
        null=True,
        help_text='Log error detail'
    )
    
    imported_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        help_text='Admin yang melakukan import'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text='Waktu selesai import'
    )
    
    class Meta:
        verbose_name = 'Log Import Soal'
        verbose_name_plural = 'Log Import Soal'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Import {self.file_name} - {self.status}"