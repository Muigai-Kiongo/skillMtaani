from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    # --- Public Views ---
    path('', views.CourseListView.as_view(), name='home'),
    path('list/', views.CourseListView.as_view(), name='course_list'),
    path('course/<slug:slug>/', views.CourseDetailView.as_view(), name='course_detail'),
    path('course/<slug:course_slug>/lesson/<int:lesson_id>/', views.LessonDetailView.as_view(), name='lesson_detail'),

    # --- Enrollment ---
    path('course/<slug:slug>/enroll/', views.student_enroll, name='student_enroll'),
    path('course/<slug:course_slug>/lesson/<int:lesson_id>/complete/', views.mark_lesson_complete, name='mark_lesson_complete'),

    # --- API Routes ---
    path('api/courses/', api_views.CourseListAPI.as_view(), name='api_course_list'),
    path('api/courses/<slug:slug>/', api_views.CourseDetailAPI.as_view(), name='api_course_detail'),

    # --- Instructor Management ---
    path('create/', views.CourseCreateView.as_view(), name='course_create'),
    path('<int:pk>/edit/', views.CourseUpdateView.as_view(), name='course_edit'),
    
    # Module & Lesson Management
    path('<int:course_id>/module/add/', views.ModuleCreateView.as_view(), name='module_add'),
    path('module/<int:module_id>/lesson/add/', views.LessonCreateView.as_view(), name='lesson_add'),

    # Resource Management
    path('<int:course_id>/resource/add/', views.AddResourceView.as_view(), name='add_course_resource'),
    path('<int:course_id>/update/add/', views.AddUpdateView.as_view(), name='add_course_update'),
]