from django.urls import path
from . import views

urlpatterns = [
    path('subtests/', views.SubtestListCreateView.as_view(), name='subtest-list-create'),
    path('subtests/<int:pk>/', views.SubtestDetailView.as_view(), name='subtest-detail'),
    path('exams/', views.ExamListCreateView.as_view(), name='exam-list-create'),
    path('exams/<int:pk>/', views.ExamDetailView.as_view(), name='exam-detail'),
    path('exams/active/', views.active_exams_list, name='active-exams-list'),
    path('exams/<int:exam_id>/start/', views.start_exam, name='start-exam'),
    path('exams/<int:exam_id>/submit/', views.submit_exam, name='submit-exam'),
    path('exams/<int:exam_id>/join/', views.join_exam, name='join-exam'),
    path('participations/', views.ExamParticipationListCreateView.as_view(), name='participation-list-create'),
    path('participations/<int:pk>/', views.ExamParticipationDetailView.as_view(), name='participation-detail'),
]

