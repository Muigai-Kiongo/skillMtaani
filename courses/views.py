from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.db.models import Q, Count
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy, reverse
from django.utils import timezone

from .models import (
    Course, Module, Lesson, Resource, 
    Assignment, Exam, Enrollment, 
    LessonProgress, AssignmentSubmission
)
from .forms import CourseForm, ModuleForm, LessonForm, ResourceForm


# ===== Public Views =====

class CourseListView(ListView):
    """List all published courses"""
    model = Course
    template_name = 'courses/course_list.html'
    context_object_name = 'object_list'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Course.objects.filter(
            is_published=True,
            status='published'
        ).annotate(
            module_count=Count('modules')
        ).order_by('-created')
        
        # Search functionality
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | 
                Q(description__icontains=query)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Add enrollment info for logged-in students
        if self.request.user.is_authenticated and self.request.user.is_student:
            context['enrollments'] = Enrollment.objects.filter(
                student=self.request.user
            ).select_related('course')
            context['completed_count'] = context['enrollments'].filter(status='completed').count()
            context['in_progress_count'] = context['enrollments'].filter(status='active').count()
            context['certificates_count'] = context['enrollments'].filter(certificate_issued=True).count()
        
        return context


class CourseDetailView(DetailView):
    """Course detail page"""
    model = Course
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'
    
    def get_queryset(self):
        return Course.objects.filter(
            is_published=True
        ).prefetch_related('modules__lessons')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object
        
        # Check if user is enrolled
        is_enrolled = False
        if self.request.user.is_authenticated:
            is_enrolled = Enrollment.objects.filter(
                student=self.request.user,
                course=course,
                status='active'
            ).exists()
        
        context['is_enrolled'] = is_enrolled
        context['total_lessons'] = Lesson.objects.filter(
            module__course=course,
            is_published=True
        ).count()
        
        return context


class LessonDetailView(LoginRequiredMixin, DetailView):
    """View lesson content"""
    model = Lesson
    template_name = 'courses/lesson_detail.html'
    context_object_name = 'lesson'
    pk_url_kwarg = 'lesson_id'
    
    def get_queryset(self):
        course_slug = self.kwargs.get('course_slug')
        return Lesson.objects.filter(
            module__course__slug=course_slug
        ).select_related('module__course')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        lesson = self.object
        course = lesson.module.course
        
        # Check enrollment
        enrollment = get_object_or_404(
            Enrollment,
            student=self.request.user,
            course=course,
            status='active'
        )
        
        # Get or create lesson progress
        lesson_progress, created = LessonProgress.objects.get_or_create(
            enrollment=enrollment,
            lesson=lesson
        )
        
        # Get previous and next lessons
        all_lessons = Lesson.objects.filter(
            module__course=course,
            is_published=True
        ).order_by('module__order', 'order')
        
        lesson_list = list(all_lessons)
        current_index = next((i for i, l in enumerate(lesson_list) if l.id == lesson.id), None)
        
        prev_lesson = lesson_list[current_index - 1] if current_index and current_index > 0 else None
        next_lesson = lesson_list[current_index + 1] if current_index is not None and current_index < len(lesson_list) - 1 else None
        
        context['course'] = course
        context['enrollment'] = enrollment
        context['lesson_progress'] = lesson_progress
        context['prev_lesson'] = prev_lesson
        context['next_lesson'] = next_lesson
        
        return context


# ===== Enrollment Views =====

@login_required
def student_enroll(request, slug):
    """Enroll student in a course"""
    course = get_object_or_404(Course, slug=slug, is_published=True)
    
    # Check if student can enroll
    if not request.user.is_student:
        messages.error(request, 'Only students can enroll in courses.')
        return redirect('course_detail', slug=slug)
    
    # Check if already enrolled
    existing_enrollment = Enrollment.objects.filter(
        student=request.user,
        course=course
    ).first()
    
    if existing_enrollment:
        if existing_enrollment.status == 'active':
            messages.info(request, 'You are already enrolled in this course.')
            return redirect('home')
        elif existing_enrollment.status == 'completed':
            messages.info(request, 'You have already completed this course.')
            return redirect('course_detail', slug=slug)
    
    # Check if student has another active enrollment
    active_enrollment = Enrollment.objects.filter(
        student=request.user,
        status='active'
    ).first()
    
    if active_enrollment:
        messages.error(
            request, 
            f'You are already enrolled in "{active_enrollment.course.title}". '
            f'Please complete or drop your current course before enrolling in a new one.'
        )
        return redirect('course_detail', slug=slug)
    
    # Check if enrollment is available
    if not course.is_enrollment_available:
        messages.error(request, 'Enrollment is not currently available for this course.')
        return redirect('course_detail', slug=slug)
    
    # Create enrollment
    enrollment = Enrollment.objects.create(
        student=request.user,
        course=course,
        status='active',
        start_date=timezone.now().date(),
        expected_completion_date=timezone.now().date() + timezone.timedelta(weeks=course.duration_weeks)
    )
    
    messages.success(
        request, 
        f'Successfully enrolled in "{course.title}"! Start learning now.'
    )
    return redirect('home')


@login_required
def mark_lesson_complete(request, course_slug, lesson_id):
    """Mark a lesson as complete"""
    if request.method == 'POST':
        course = get_object_or_404(Course, slug=course_slug)
        lesson = get_object_or_404(Lesson, id=lesson_id)
        
        enrollment = get_object_or_404(
            Enrollment,
            student=request.user,
            course=course,
            status='active'
        )
        
        lesson_progress, created = LessonProgress.objects.get_or_create(
            enrollment=enrollment,
            lesson=lesson
        )
        
        lesson_progress.mark_complete()
        
        messages.success(request, f'Lesson "{lesson.title}" marked as complete!')
        return redirect('lesson_detail', course_slug=course_slug, lesson_id=lesson_id)
    
    return redirect('course_list')


# ===== Instructor Views =====

class InstructorRequiredMixin(UserPassesTestMixin):
    """Mixin to ensure user is an instructor"""
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_instructor


class CourseCreateView(InstructorRequiredMixin, CreateView):
    """Create a new course (instructors only)"""
    model = Course
    form_class = CourseForm
    template_name = 'courses/course_form.html'
    
    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, f'Course "{form.instance.title}" created successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('course_detail', kwargs={'slug': self.object.slug})


class CourseUpdateView(InstructorRequiredMixin, UpdateView):
    """Update course (owner only)"""
    model = Course
    form_class = CourseForm
    template_name = 'courses/course_form.html'
    
    def get_queryset(self):
        return Course.objects.filter(owner=self.request.user)
    
    def form_valid(self, form):
        messages.success(self.request, f'Course "{form.instance.title}" updated successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('course_detail', kwargs={'slug': self.object.slug})


class ModuleCreateView(InstructorRequiredMixin, CreateView):
    """Add module to course"""
    model = Module
    form_class = ModuleForm
    template_name = 'courses/module_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.course = get_object_or_404(
            Course, 
            id=self.kwargs['course_id'],
            owner=request.user
        )
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.course = self.course
        
        # Auto-increment order
        last_module = Module.objects.filter(course=self.course).order_by('-order').first()
        if last_module:
            form.instance.order = last_module.order + 1
        else:
            form.instance.order = 1
        
        messages.success(self.request, f'Module "{form.instance.title}" added successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('course_detail', kwargs={'slug': self.course.slug})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['course'] = self.course
        return context


class LessonCreateView(InstructorRequiredMixin, CreateView):
    """Add lesson to module"""
    model = Lesson
    form_class = LessonForm
    template_name = 'courses/lesson_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.module = get_object_or_404(
            Module, 
            id=self.kwargs['module_id'],
            course__owner=request.user
        )
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.module = self.module
        
        # Auto-increment order
        last_lesson = Lesson.objects.filter(module=self.module).order_by('-order').first()
        if last_lesson:
            form.instance.order = last_lesson.order + 1
        else:
            form.instance.order = 1
        
        messages.success(self.request, f'Lesson "{form.instance.title}" added successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('course_detail', kwargs={'slug': self.module.course.slug})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['module'] = self.module
        context['course'] = self.module.course
        return context


class AddResourceView(InstructorRequiredMixin, CreateView):
    """Add resource to course"""
    model = Resource
    form_class = ResourceForm
    template_name = 'courses/resource_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.course = get_object_or_404(
            Course, 
            id=self.kwargs['course_id'],
            owner=request.user
        )
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.course = self.course
        messages.success(self.request, f'Resource "{form.instance.title}" added successfully!')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('course_detail', kwargs={'slug': self.course.slug})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['course'] = self.course
        return context


# Placeholder for AddUpdateView (you can implement this based on your needs)
class AddUpdateView(InstructorRequiredMixin, CreateView):
    """Add course update/announcement"""
    template_name = 'courses/update_form.html'
    
    def get(self, request, *args, **kwargs):
        messages.info(request, 'Course updates feature coming soon!')
        return redirect('course_detail', slug=self.kwargs.get('slug', ''))


# ===== Landing Page =====

def landing_page(request):
    """Public landing page"""
    courses = Course.objects.filter(is_published=True, status='published')[:6]
    total_courses = Course.objects.filter(is_published=True).count()
    
    context = {
        'courses': courses,
        'total_courses': total_courses,
    }
    return render(request, 'courses/landing.html', context)