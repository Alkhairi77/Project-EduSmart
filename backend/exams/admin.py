from django.contrib import admin
from .models import Subtest, Exam, ExamParticipation


@admin.register(Subtest)
class SubtestAdmin(admin.ModelAdmin):
    """Admin interface untuk Subtest model"""
    
    list_display = ['name', 'duration_minutes', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']


class ExamParticipationInline(admin.TabularInline):
    """Inline admin untuk ExamParticipation"""
    model = ExamParticipation
    extra = 0
    readonly_fields = ['started_at', 'completed_at', 'time_spent_minutes']
    fields = ['student', 'status', 'attempt_number', 'started_at', 'completed_at', 'time_spent_minutes']


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    """Admin interface untuk Exam model"""
    
    list_display = [
        'name', 'get_subtests', 'status', 'start_time', 'end_time', 
        'total_duration_minutes', 'max_attempts', 'created_by', 'created_at'
    ]
    
    list_filter = [
        'status', 'is_randomized', 'show_correct_answer', 
        'created_at', 'created_by'
    ]
    
    search_fields = ['name', 'description']
    
    ordering = ['-start_time']
    
    inlines = [ExamParticipationInline]
    
    fieldsets = (
        ('Informasi Ujian', {
            'fields': ('name', 'description', 'subtests')
        }),
        ('Waktu Ujian', {
            'fields': ('start_time', 'end_time', 'total_duration_minutes')
        }),
        ('Pengaturan', {
            'fields': ('status', 'max_attempts', 'is_randomized', 'show_correct_answer')
        }),
        ('Peserta', {
            'fields': (),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )
    
    filter_horizontal = ['subtests']
    
    readonly_fields = ['total_duration_minutes']
    
    def get_subtests(self, obj):
        return ", ".join([subtest.name for subtest in obj.subtests.all()])
    get_subtests.short_description = 'Subtests'
    
    def save_model(self, request, obj, form, change):
        if not change:  # Jika baru dibuat
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(ExamParticipation)
class ExamParticipationAdmin(admin.ModelAdmin):
    """Admin interface untuk ExamParticipation model"""
    
    list_display = [
        'student', 'exam', 'status', 'attempt_number', 
        'started_at', 'completed_at', 'time_spent_minutes'
    ]
    
    list_filter = [
        'status', 'attempt_number', 'started_at', 'completed_at', 'exam'
    ]
    
    search_fields = [
        'student__username', 'student__first_name', 'student__last_name', 
        'exam__name'
    ]
    
    ordering = ['-started_at']
    
    readonly_fields = ['time_spent_minutes']