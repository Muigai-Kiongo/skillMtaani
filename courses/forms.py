from django import forms
from .models import Course, Module, Lesson, Resource, Assignment, Exam


class CourseForm(forms.ModelForm):
    """Form for creating/editing courses"""
    
    class Meta:
        model = Course
        fields = [
            'title','slug','description', 'description', 'thumbnail',
            'price', 'duration_weeks', 'total_hours',
            'difficulty', 'prerequisites', 'what_you_learn', 
            'requirements', 'target_audience',
            'max_students', 'is_enrollment_open',
            'enrollment_start_date', 'enrollment_end_date',
            'status', 'is_published'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': 'Course Title'
            }),
            'short_description': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': 'Brief course summary (max 300 characters)'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 6,
                'placeholder': 'Detailed course description'
            }),
            'thumbnail': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'accept': 'image/*'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'duration_weeks': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '12'
            }),
            'total_hours': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '40'
            }),
            'difficulty': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none'
            }),
            'prerequisites': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 3,
                'placeholder': 'What knowledge or skills are required?'
            }),
            'what_you_learn': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 4,
                'placeholder': 'What will students learn? (one per line)'
            }),
            'requirements': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 3,
                'placeholder': 'Course requirements (one per line)'
            }),
            'target_audience': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 3,
                'placeholder': 'Who is this course for? (one per line)'
            }),
            'max_students': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '50'
            }),
            'is_enrollment_open': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500'
            }),
            'enrollment_start_date': forms.DateInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'type': 'date'
            }),
            'enrollment_end_date': forms.DateInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'type': 'date'
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500'
            }),
        }


class ModuleForm(forms.ModelForm):
    """Form for creating/editing course modules"""
    
    class Meta:
        model = Module
        fields = ['title', 'description', 'duration_hours', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': 'Module Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 4,
                'placeholder': 'Module description'
            }),
            'duration_hours': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '5'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500'
            }),
        }


class LessonForm(forms.ModelForm):
    """Form for creating/editing lessons"""
    
    class Meta:
        model = Lesson
        fields = [
            'title', 'lesson_type', 'content', 'video_url', 
            'duration_minutes', 'is_published', 'is_preview'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': 'Lesson Title'
            }),
            'lesson_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none'
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 6,
                'placeholder': 'Lesson content/description'
            }),
            'video_url': forms.URLInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': 'https://youtube.com/watch?v=...'
            }),
            'duration_minutes': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '15'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500'
            }),
            'is_preview': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500'
            }),
        }


class ResourceForm(forms.ModelForm):
    """Form for uploading course resources"""
    
    class Meta:
        model = Resource
        fields = ['title', 'description', 'resource_type', 'file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': 'Resource Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 3,
                'placeholder': 'Resource description'
            }),
            'resource_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none'
            }),
            'file': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none'
            }),
        }


class AssignmentForm(forms.ModelForm):
    """Form for creating assignments"""
    
    class Meta:
        model = Assignment
        fields = [
            'title', 'description', 'instructions',
            'max_score', 'passing_score', 'due_days_after_start',
            'allow_late_submission'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': 'Assignment Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 4,
                'placeholder': 'Assignment description'
            }),
            'instructions': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 6,
                'placeholder': 'Step-by-step instructions'
            }),
            'max_score': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '100'
            }),
            'passing_score': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '70'
            }),
            'due_days_after_start': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '7'
            }),
            'allow_late_submission': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500'
            }),
        }


class ExamForm(forms.ModelForm):
    """Form for creating exams"""
    
    class Meta:
        model = Exam
        fields = [
            'title', 'description', 'exam_type',
            'duration_minutes', 'max_score', 'passing_score',
            'max_attempts', 'is_published'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': 'Exam Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'rows': 4,
                'placeholder': 'Exam description'
            }),
            'exam_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none'
            }),
            'duration_minutes': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '60'
            }),
            'max_score': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '100'
            }),
            'passing_score': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '70'
            }),
            'max_attempts': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none',
                'placeholder': '3'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500'
            }),
        }