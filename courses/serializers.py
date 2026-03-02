from rest_framework import serializers
from .models import Course, Module, Lesson, Resource


class LessonSerializer(serializers.ModelSerializer):
    """Serializer for lessons"""
    class Meta:
        model = Lesson
        fields = [
            'id', 'title', 'lesson_type', 'content', 
            'video_url', 'duration_minutes', 'order', 
            'is_published', 'is_preview'
        ]


class ModuleSerializer(serializers.ModelSerializer):
    """Serializer for modules with lessons"""
    lessons = LessonSerializer(many=True, read_only=True)
    
    class Meta:
        model = Module
        fields = [
            'id', 'title', 'description', 'order', 
            'is_published', 'duration_hours', 'lessons'
        ]


class CourseSerializer(serializers.ModelSerializer):
    """Basic course serializer for list view"""
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    enrolled_count = serializers.IntegerField(source='enrolled_students_count', read_only=True)
    module_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'short_description', 
            'thumbnail', 'price', 'duration_weeks', 
            'difficulty', 'owner_username', 'enrolled_count',
            'module_count', 'is_published', 'created'
        ]
    
    def get_module_count(self, obj):
        return obj.modules.filter(is_published=True).count()


class CourseDetailSerializer(serializers.ModelSerializer):
    """Detailed course serializer with modules and lessons"""
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    modules = ModuleSerializer(many=True, read_only=True)
    enrolled_count = serializers.IntegerField(source='enrolled_students_count', read_only=True)
    is_enrollment_available = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'description', 'short_description',
            'thumbnail', 'price', 'duration_weeks', 'total_hours',
            'difficulty', 'prerequisites', 'what_you_learn',
            'requirements', 'target_audience', 'max_students',
            'is_enrollment_open', 'enrollment_start_date', 'enrollment_end_date',
            'status', 'is_published', 'owner_username', 'modules',
            'enrolled_count', 'is_enrollment_available', 'created', 'updated'
        ]


class ResourceSerializer(serializers.ModelSerializer):
    """Serializer for course resources"""
    class Meta:
        model = Resource
        fields = [
            'id', 'title', 'description', 'resource_type',
            'file', 'file_size', 'created'
        ]