from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class StudentAnswer(models.Model):
    """Jawaban siswa untuk setiap soal"""
    
    participation = models.ForeignKey(
        'exams.ExamParticipation',
        on_delete=models.CASCADE,
        related_name='answers',
        help_text='Partisipasi ujian siswa'
    )
    
    question = models.ForeignKey(
        'questions.Question',
        on_delete=models.CASCADE,
        related_name='student_answers',
        help_text='Soal yang dijawab'
    )
    
    # Jawaban siswa
    selected_choice = models.ForeignKey(
        'questions.Choice',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        help_text='Pilihan yang dipilih siswa'
    )
    
    essay_answer = models.TextField(
        blank=True,
        null=True,
        help_text='Jawaban esai siswa'
    )
    
    is_correct = models.BooleanField(
        default=False,
        help_text='Apakah jawaban benar'
    )
    
    # Waktu menjawab
    answered_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Waktu menjawab soal'
    )
    
    time_spent_seconds = models.PositiveIntegerField(
        default=0,
        help_text='Waktu yang dihabiskan untuk menjawab (detik)'
    )
    
    class Meta:
        verbose_name = 'Jawaban Siswa'
        verbose_name_plural = 'Jawaban Siswa'
        unique_together = ['participation', 'question']
        ordering = ['participation', 'question']
    
    def __str__(self):
        return f"{self.participation.student.get_full_name()} - {self.question.subtest.name}"


class ExamResult(models.Model):
    """Hasil ujian siswa"""
    
    participation = models.OneToOneField(
        'exams.ExamParticipation',
        on_delete=models.CASCADE,
        related_name='result',
        help_text='Partisipasi ujian yang menghasilkan hasil ini'
    )
    
    # Skor mentah
    total_questions = models.PositiveIntegerField(
        default=0,
        help_text='Total soal'
    )
    
    correct_answers = models.PositiveIntegerField(
        default=0,
        help_text='Jumlah jawaban benar'
    )
    
    wrong_answers = models.PositiveIntegerField(
        default=0,
        help_text='Jumlah jawaban salah'
    )
    
    unanswered = models.PositiveIntegerField(
        default=0,
        help_text='Jumlah soal tidak dijawab'
    )
    
    # Skor IRT
    theta_score = models.FloatField(
        default=0.0,
        help_text='Skor theta (kemampuan) dari IRT'
    )
    
    theta_se = models.FloatField(
        default=0.0,
        help_text='Standard error dari theta'
    )
    
    # Skor konversi
    raw_score = models.FloatField(
        default=0.0,
        help_text='Skor mentah'
    )
    
    scaled_score = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1000.0)],
        help_text='Skor terkonversi (0-1000)'
    )
    
    percentile = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text='Persentil (0-100)'
    )
    
    # Metadata
    calculated_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Waktu perhitungan hasil'
    )
    
    is_final = models.BooleanField(
        default=False,
        help_text='Apakah hasil sudah final'
    )
    
    class Meta:
        verbose_name = 'Hasil Ujian'
        verbose_name_plural = 'Hasil Ujian'
        ordering = ['-scaled_score']
    
    def __str__(self):
        return f"{self.participation.student.get_full_name()} - {self.scaled_score:.0f}"
    
    @property
    def accuracy_percentage(self):
        if self.total_questions == 0:
            return 0
        return (self.correct_answers / self.total_questions) * 100


class SubtestResult(models.Model):
    """Hasil per subtest"""
    
    exam_result = models.ForeignKey(
        ExamResult,
        on_delete=models.CASCADE,
        related_name='subtest_results',
        help_text='Hasil ujian yang memiliki hasil subtest ini'
    )
    
    subtest = models.ForeignKey(
        'exams.Subtest',
        on_delete=models.CASCADE,
        related_name='exam_results',
        help_text='Subtest'
    )
    
    # Skor per subtest
    total_questions = models.PositiveIntegerField(
        default=0,
        help_text='Total soal subtest'
    )
    
    correct_answers = models.PositiveIntegerField(
        default=0,
        help_text='Jawaban benar'
    )
    
    raw_score = models.FloatField(
        default=0.0,
        help_text='Skor mentah'
    )
    
    scaled_score = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1000.0)],
        help_text='Skor terkonversi'
    )
    
    theta_score = models.FloatField(
        default=0.0,
        help_text='Skor theta IRT'
    )
    
    class Meta:
        verbose_name = 'Hasil Subtest'
        verbose_name_plural = 'Hasil Subtest'
        unique_together = ['exam_result', 'subtest']
        ordering = ['subtest']
    
    def __str__(self):
        return f"{self.exam_result.participation.student.get_full_name()} - {self.subtest.name}"


class Ranking(models.Model):
    """Ranking siswa dalam ujian"""
    
    exam = models.ForeignKey(
        'exams.Exam',
        on_delete=models.CASCADE,
        related_name='rankings',
        help_text='Ujian yang memiliki ranking ini'
    )
    
    student = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='rankings',
        help_text='Siswa yang mendapat ranking'
    )
    
    rank = models.PositiveIntegerField(
        help_text='Peringkat (1, 2, 3, dst)'
    )
    
    scaled_score = models.FloatField(
        help_text='Skor terkonversi'
    )
    
    percentile = models.FloatField(
        help_text='Persentil'
    )
    
    total_participants = models.PositiveIntegerField(
        help_text='Total peserta ujian'
    )
    
    calculated_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Waktu perhitungan ranking'
    )
    
    class Meta:
        verbose_name = 'Ranking'
        verbose_name_plural = 'Ranking'
        unique_together = ['exam', 'student']
        ordering = ['rank']
    
    def __str__(self):
        return f"#{self.rank} - {self.student.get_full_name()} ({self.scaled_score:.0f})"


class IRTParameter(models.Model):
    """Parameter IRT untuk kalibrasi soal"""
    
    question = models.OneToOneField(
        'questions.Question',
        on_delete=models.CASCADE,
        related_name='irt_parameters',
        help_text='Soal yang memiliki parameter IRT ini'
    )
    
    # Parameter 3PL
    discrimination = models.FloatField(
        help_text='Parameter diskriminasi (a)'
    )
    
    difficulty = models.FloatField(
        help_text='Parameter kesulitan (b)'
    )
    
    guessing = models.FloatField(
        help_text='Parameter tebakan (c)'
    )
    
    # Statistik
    sample_size = models.PositiveIntegerField(
        help_text='Ukuran sampel untuk kalibrasi'
    )
    
    reliability = models.FloatField(
        help_text='Reliabilitas parameter'
    )
    
    # Metadata
    calibrated_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Waktu kalibrasi'
    )
    
    calibrated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        help_text='Admin yang melakukan kalibrasi'
    )
    
    class Meta:
        verbose_name = 'Parameter IRT'
        verbose_name_plural = 'Parameter IRT'
        ordering = ['-calibrated_at']
    
    def __str__(self):
        return f"{self.question.subtest.name} - a={self.discrimination:.2f}, b={self.difficulty:.2f}, c={self.guessing:.2f}"