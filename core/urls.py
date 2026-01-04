from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('questionnaire/', views.questionnaire, name='questionnaire'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('field_journal/', views.field_journal, name='field_journal'),
    path('guide/', views.guide_utilisation, name='guide_utilisation'),
    path('documentation/', views.documentation, name='documentation'),
    path('support/', views.support, name='support'),
    path('faq/', views.faq, name='faq'),
    path('user_guide/', views.user_guide, name='user_guide'),
    path('api/expenses_stats/', views.expenses_stats, name='expenses_stats'),
    path('students/', views.student_list, name='student_list'),
    path('students/export/csv/', views.student_export_csv, name='student_export_csv'),
    path('students/edit/<int:pk>/', views.student_edit, name='student_edit'),
    path('students/delete/<int:pk>/', views.student_delete, name='student_delete'),
    path('anomalies/', views.anomalies_list, name='anomalies_list'),
    path('comparison/', views.comparison_view, name='comparison'),
]
