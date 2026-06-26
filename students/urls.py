from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Home/Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Student CRUD
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_add, name='student_add'),
    path('students/<int:pk>/edit/', views.student_edit, name='student_edit'),
    path('students/<int:pk>/delete/', views.student_delete, name='student_delete'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    
    # Subject CRUD - MAKE SURE THESE EXIST
    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/add/', views.subject_add, name='subject_add'),
    path('subjects/<int:pk>/edit/', views.subject_edit, name='subject_edit'),
    path('subjects/<int:pk>/delete/', views.subject_delete, name='subject_delete'),
    
    # Marks Management
    path('marks/add/', views.mark_add, name='mark_add'),
    path('marks/<int:pk>/edit/', views.mark_edit, name='mark_edit'),
    path('marks/<int:pk>/delete/', views.mark_delete, name='mark_delete'),
    
    # Student Marks
    path('student/<int:student_id>/marks/', views.student_marks, name='student_marks'),
    
    # Reports
    path('reports/', views.reports, name='reports'),
    path('reports/top-performers/', views.top_performers, name='top_performers'),
    
    # Export
    path('export/excel/', views.export_excel, name='export_excel'),
    path('student/<int:student_id>/pdf/', views.download_pdf_report, name='pdf_report'),
]