from django.contrib import admin
from .models import Question, Choice, QuestionImage, QuestionImportLog


class ChoiceInline(admin.TabularInline):
    """Inline admin untuk Choice"""
    model = Choice
    extra = 4
    ordering = ['order']


class QuestionImageInline(admin.TabularInline):
    """Inline admin untuk QuestionImage"""
    model = QuestionImage
    extra = 1
    ordering = ['order']


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin interface untuk Question model"""
    
    list_display = [
        'subtest', 'question_type', 'difficulty', 'is_active', 
        'discrimination', 'difficulty_irt', 'guessing', 'created_at'
    ]
    
    list_filter = [
        'subtest', 'question_type', 'difficulty', 'is_active', 
        'created_at', 'created_by'
    ]
    
    search_fields = ['question_text', 'subtest__name']
    
    ordering = ['-created_at']
    
    inlines = [ChoiceInline, QuestionImageInline]
    
    fieldsets = (
        ('Soal', {
            'fields': ('subtest', 'question_text', 'question_type', 'difficulty')
        }),
        ('Parameter IRT', {
            'fields': ('discrimination', 'difficulty_irt', 'guessing'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'created_by')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # Jika baru dibuat
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(QuestionImportLog)
class QuestionImportLogAdmin(admin.ModelAdmin):
    """Admin interface untuk QuestionImportLog model"""
    
    list_display = [
        'file_name', 'status', 'total_rows', 'success_count', 
        'error_count', 'imported_by', 'created_at', 'completed_at'
    ]
    
    list_filter = ['status', 'created_at', 'imported_by']
    
    search_fields = ['file_name', 'imported_by__username']
    
    ordering = ['-created_at']
    
    readonly_fields = [
        'file_name', 'file_path', 'total_rows', 'success_count', 
        'error_count', 'error_log', 'created_at', 'completed_at'
    ]
    
    def has_add_permission(self, request):
        return False  # Import log hanya dibuat melalui import, tidak manual