from django.apps import AppConfig


class ExamsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'exams'
    
    def ready(self):
        # Import sinyal m2m agar terdaftar
        from . import signals  # noqa: F401