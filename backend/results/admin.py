from django.contrib import admin
from .models import StudentAnswer, ExamResult, SubtestResult, Ranking, IRTParameter


@admin.register(StudentAnswer)
class StudentAnswerAdmin(admin.ModelAdmin):
    """Admin interface untuk StudentAnswer model"""
    
    list_display = [
        'participation', 'question', 'selected_choice', 'is_correct', 
        'answered_at', 'time_spent_seconds'
    ]
    
    list_filter = [
        'is_correct', 'answered_at', 'participation__exam', 
        'question__subtest'
    ]
    
    search_fields = [
        'participation__student__username', 'participation__student__first_name',
        'question__question_text', 'question__subtest__name'
    ]
    
    ordering = ['-answered_at']
    
    readonly_fields = ['answered_at', 'time_spent_seconds']


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    """Admin interface untuk ExamResult model"""
    
    list_display = [
        'participation', 'total_questions', 'correct_answers', 
        'scaled_score', 'percentile', 'is_final', 'calculated_at'
    ]
    
    list_filter = [
        'is_final', 'calculated_at', 'participation__exam'
    ]
    
    search_fields = [
        'participation__student__username', 'participation__student__first_name',
        'participation__exam__name'
    ]
    
    ordering = ['-scaled_score']
    
    readonly_fields = [
        'total_questions', 'correct_answers', 'wrong_answers', 'unanswered',
        'theta_score', 'theta_se', 'raw_score', 'scaled_score', 'percentile',
        'calculated_at'
    ]
    
    fieldsets = (
        ('Informasi Hasil', {
            'fields': ('participation', 'is_final')
        }),
        ('Skor Mentah', {
            'fields': ('total_questions', 'correct_answers', 'wrong_answers', 'unanswered')
        }),
        ('Skor IRT', {
            'fields': ('theta_score', 'theta_se'),
            'classes': ('collapse',)
        }),
        ('Skor Konversi', {
            'fields': ('raw_score', 'scaled_score', 'percentile')
        }),
        ('Metadata', {
            'fields': ('calculated_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(SubtestResult)
class SubtestResultAdmin(admin.ModelAdmin):
    """Admin interface untuk SubtestResult model"""
    
    list_display = [
        'exam_result', 'subtest', 'total_questions', 'correct_answers',
        'scaled_score', 'theta_score'
    ]
    
    list_filter = ['subtest', 'exam_result__participation__exam']
    
    search_fields = [
        'exam_result__participation__student__username',
        'subtest__name'
    ]
    
    ordering = ['exam_result', 'subtest']


@admin.register(Ranking)
class RankingAdmin(admin.ModelAdmin):
    """Admin interface untuk Ranking model"""
    
    list_display = [
        'exam', 'student', 'rank', 'scaled_score', 'percentile', 
        'total_participants', 'calculated_at'
    ]
    
    list_filter = ['exam', 'calculated_at']
    
    search_fields = [
        'student__username', 'student__first_name', 'student__last_name',
        'exam__name'
    ]
    
    ordering = ['exam', 'rank']
    
    readonly_fields = ['calculated_at']


@admin.register(IRTParameter)
class IRTParameterAdmin(admin.ModelAdmin):
    """Admin interface untuk IRTParameter model"""
    
    list_display = [
        'question', 'discrimination', 'difficulty', 'guessing',
        'sample_size', 'reliability', 'calibrated_at'
    ]
    
    list_filter = ['calibrated_at', 'calibrated_by']
    
    search_fields = [
        'question__question_text', 'question__subtest__name'
    ]
    
    ordering = ['-calibrated_at']
    
    readonly_fields = ['calibrated_at']