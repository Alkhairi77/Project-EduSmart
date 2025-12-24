from django.urls import path
from . import views

urlpatterns = [
    path('answers/', views.StudentAnswerListCreateView.as_view(), name='answer-list-create'),
    path('answers/<int:pk>/', views.StudentAnswerDetailView.as_view(), name='answer-detail'),
    path('answers/submit/', views.submit_answer, name='submit-answer'),
    path('results/', views.ExamResultListCreateView.as_view(), name='result-list-create'),
    path('results/<int:pk>/', views.ExamResultDetailView.as_view(), name='result-detail'),
    path('results/recent/', views.recent_results_list, name='recent-results-list'),
    path('results/<int:participation_id>/calculate/', views.calculate_result, name='calculate-result'),
    path('results/<int:participation_id>/summary/', views.exam_summary, name='exam-summary'),
    path('irt-parameters/invalid/', views.invalid_irt_parameters, name='invalid-irt-parameters'),
    path('rankings/', views.RankingListCreateView.as_view(), name='ranking-list-create'),
    path('rankings/<int:pk>/', views.RankingDetailView.as_view(), name='ranking-detail'),
    path('rankings/exam/<int:exam_id>/', views.exam_rankings, name='exam-rankings'),
    path('irt-parameters/', views.IRTParameterListCreateView.as_view(), name='irt-parameter-list-create'),
    path('irt-parameters/<int:pk>/', views.IRTParameterDetailView.as_view(), name='irt-parameter-detail'),
    path('irt-parameters/calibrate/', views.calibrate_irt_parameters, name='calibrate-irt-parameters'),
    path('results/<int:result_id>/download-pdf/', views.download_result_pdf, name='download-result-pdf'),
    path('results/download-summary-pdf/', views.download_results_summary_pdf, name='download-results-summary-pdf'),
]

