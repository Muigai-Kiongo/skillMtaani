from django.urls import path
from courses import api_views

app_name = 'courses_api'

urlpatterns = [
    # List all published courses: /api/courses/
    path('', api_views.CourseListAPI.as_view(), name='course_list'),
    
    # Get a specific course by slug: /api/courses/<slug>/
    path('<slug:slug>/', api_views.CourseDetailAPI.as_view(), name='course_detail'),
]