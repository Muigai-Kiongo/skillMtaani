from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.utils import timezone

from courses.models import Course, Resource, Enrollment, LessonProgress
from users.decorators import student_required


@login_required
@student_required
def student_dashboard(request):
    """Student dashboard showing enrolled courses"""
    enrollments = Enrollment.objects.filter(
        student=request.user
    ).select_related('course').order_by('-enrolled_date')
    
    # Get available courses (not enrolled)
    enrolled_course_ids = enrollments.values_list('course_id', flat=True)
    available_courses = Course.objects.filter(
        is_published=True,
        status='published'
    ).exclude(id__in=enrolled_course_ids)[:6]
    
    # Calculate stats
    completed_count = enrollments.filter(status='completed').count()
    in_progress_count = enrollments.filter(status='active').count()
    certificates_count = enrollments.filter(certificate_issued=True).count()
    
    # Update progress for active enrollments
    for enrollment in enrollments.filter(status='active'):
        enrollment.calculate_progress()
    
    context = {
        'enrollments': enrollments,
        'available_courses': available_courses,
        'completed_count': completed_count,
        'in_progress_count': in_progress_count,
        'certificates_count': certificates_count,
    }
    return render(request, 'students/dashboard.html', context)


@login_required
@student_required
def my_courses(request):
    """View all student's courses"""
    enrollments = Enrollment.objects.filter(
        student=request.user
    ).select_related('course').order_by('-enrolled_date')
    
    # Filter by status if specified
    status = request.GET.get('status')
    if status in ['active', 'completed', 'dropped']:
        enrollments = enrollments.filter(status=status)
    
    context = {
        'enrollments': enrollments,
        'current_status': status,
    }
    return render(request, 'students/my_courses.html', context)


@login_required
@student_required
def course_progress(request, slug):
    """Detailed course progress view"""
    course = get_object_or_404(Course, slug=slug)
    enrollment = get_object_or_404(
        Enrollment,
        student=request.user,
        course=course
    )
    
    # Update progress
    enrollment.calculate_progress()
    
    # Get lesson progress
    lesson_progress = LessonProgress.objects.filter(
        enrollment=enrollment
    ).select_related('lesson__module').order_by(
        'lesson__module__order',
        'lesson__order'
    )
    
    # Get resources
    course_resources = Resource.objects.filter(
        course=course
    )
    
    context = {
        'course': course,
        'enrollment': enrollment,
        'lesson_progress': lesson_progress,
        'course_resources': course_resources,
    }
    return render(request, 'students/course_progress.html', context)


@login_required
@student_required
def my_certificates(request):
    """View student's certificates"""
    enrollments = Enrollment.objects.filter(
        student=request.user,
        certificate_issued=True
    ).select_related('course').order_by('-certificate_date')
    
    context = {
        'enrollments': enrollments,
    }
    return render(request, 'students/certificates.html', context)


@login_required
@student_required
def download_certificate(request, enrollment_id):
    """Download/generate certificate PDF"""
    enrollment = get_object_or_404(
        Enrollment,
        id=enrollment_id,
        student=request.user,
        certificate_issued=True
    )
    
    # TODO: Implement PDF generation
    messages.info(request, 'Certificate download feature coming soon!')
    return redirect('my_certificates')


@login_required
@student_required
def drop_course(request, slug):
    """Drop/unenroll from a course"""
    if request.method == 'POST':
        course = get_object_or_404(Course, slug=slug)
        enrollment = get_object_or_404(
            Enrollment,
            student=request.user,
            course=course,
            status='active'
        )
        
        enrollment.status = 'dropped'
        enrollment.save()
        
        messages.success(request, f'You have dropped the course: {course.title}')
        return redirect('student_dashboard')
    
    return redirect('student_dashboard')


@login_required
@student_required
def student_profile(request):
    """Student profile page"""
    enrollments = Enrollment.objects.filter(
        student=request.user
    ).select_related('course')
    
    # Calculate overall statistics
    total_courses = enrollments.count()
    completed_courses = enrollments.filter(status='completed').count()
    total_certificates = enrollments.filter(certificate_issued=True).count()
    
    # Calculate average progress
    active_enrollments = enrollments.filter(status='active')
    if active_enrollments.exists():
        avg_progress = active_enrollments.aggregate(
            avg=Avg('progress_percentage')
        )['avg'] or 0
    else:
        avg_progress = 0
    
    context = {
        'enrollments': enrollments,
        'total_courses': total_courses,
        'completed_courses': completed_courses,
        'total_certificates': total_certificates,
        'avg_progress': round(avg_progress, 2),
    }
    return render(request, 'students/profile.html', context)


@login_required
@student_required
def my_assignments(request):
    """View all student assignments"""
    # TODO: Implement when assignment submission is ready
    messages.info(request, 'Assignments feature coming soon!')
    return redirect('student_dashboard')


@login_required
@student_required
def my_exams(request):
    """View all student exams"""
    # TODO: Implement when exam system is ready
    messages.info(request, 'Exams feature coming soon!')
    return redirect('student_dashboard')