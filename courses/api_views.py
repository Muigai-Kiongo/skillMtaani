from rest_framework import generics
from .models import Course
from .serializers import CourseSerializer, CourseDetailSerializer

class CourseListAPI(generics.ListAPIView):
    queryset = Course.objects.filter(is_published=True)
    serializer_class = CourseSerializer

class CourseDetailAPI(generics.RetrieveAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseDetailSerializer
    lookup_field = 'slug'