from django.urls import path
from . import views



urlpatterns = [
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('course/<slug:slug>/progress/', views.course_progress, name='course_progress'),
    path('certificates/', views.my_certificates, name='my_certificates'),
    path('certificate/<int:enrollment_id>/download/', views.download_certificate, name='download_certificate'),
    path('course/<slug:slug>/drop/', views.drop_course, name='drop_course'),
    path('profile/', views.student_profile, name='student_profile'),
    path('assignments/', views.my_assignments, name='my_assignments'),
    path('exams/', views.my_exams, name='my_exams'),
]