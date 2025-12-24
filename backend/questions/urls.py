from django.urls import path
from . import views

urlpatterns = [
    path('subtests/', views.SubtestListCreateView.as_view(), name='subtest-list-create'),
    path('subtests/<int:pk>/', views.SubtestDetailView.as_view(), name='subtest-detail'),
    path('questions/', views.QuestionListCreateView.as_view(), name='question-list-create'),
    path('questions/<int:pk>/', views.QuestionDetailView.as_view(), name='question-detail'),
    path('import-excel/', views.import_questions_excel, name='import-questions-excel'),
    path('import-logs/', views.import_logs_list, name='import-logs-list'),
    path('import-template/', views.download_import_template, name='import-template'),
]

