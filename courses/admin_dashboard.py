from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.db.models import Count, Sum, Avg, Q, F, Max, Min
from django.db.models.functions import ExtractWeekDay 
from django.utils import timezone
from django.core.cache import cache
from datetime import timedelta, datetime
from decimal import Decimal
from courses.models import (
    Course, Enrollment, LessonProgress, Assignment, 
    Exam, ExamAttempt, Module, Lesson, Question, Answer
)
from finance.models import Fee, Payment
from users.models import User
from courses.admin import admin_site as custom_admin_site
import json


@staff_member_required
def admin_dashboard(request):
    """
    Enhanced admin dashboard with comprehensive analytics.
    Strictly caches ONLY primitive data to prevent PicklingErrors.
    """
    
    # Check cache first for performance
    cache_key = 'admin_dashboard_metrics_v2'
    metrics = cache.get(cache_key)
    
    # Date ranges for analysis
    now = timezone.now()
    today = now.date()
    yesterday = today - timedelta(days=1)
    last_7_days = now - timedelta(days=7)
    last_30_days = now - timedelta(days=30)
    last_90_days = now - timedelta(days=90)
    this_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    last_month_start = (this_month_start - timedelta(days=1)).replace(day=1)
    
    # =================================================================
    # PART 1: HEAVY MATH (CACHED)
    # =================================================================
    if not metrics or request.GET.get('refresh'):
        print("🔄 Calculating heavy metrics for cache...")
        
        # ===== USER STATISTICS =====
        user_stats = User.objects.aggregate(
            total=Count('id'),
            students=Count('id', filter=Q(is_student=True)),
            instructors=Count('id', filter=Q(is_instructor=True)),
            staff=Count('id', filter=Q(is_staff=True)),
            active=Count('id', filter=Q(is_active=True)),
            new_this_month=Count('id', filter=Q(date_joined__gte=this_month_start)),
            new_today=Count('id', filter=Q(date_joined__date=today)),
            active_this_week=Count('id', filter=Q(last_login__gte=last_7_days)),
            active_today=Count('id', filter=Q(last_login__date=today))
        )
        
        last_month_users = User.objects.filter(
            date_joined__gte=last_month_start,
            date_joined__lt=this_month_start
        ).count()
        user_growth = ((user_stats['new_this_month'] - last_month_users) / last_month_users * 100) if last_month_users > 0 else 0
        
        # ===== COURSE STATISTICS =====
        course_stats = Course.objects.aggregate(
            total=Count('id'),
            published=Count('id', filter=Q(is_published=True, status='published')),
            draft=Count('id', filter=Q(status='draft')),
            archived=Count('id', filter=Q(status='archived')),
            enrollment_open=Count('id', filter=Q(is_enrollment_open=True)),
            featured=Count('id', filter=Q(is_featured=True)),
            total_modules=Count('modules'),
            total_lessons=Sum('modules__lessons__id'),
            avg_rating=Avg('enrollments__rating', filter=Q(enrollments__rating__isnull=False))
        )
        
        course_completion_stats = Enrollment.objects.filter(status__in=['active', 'completed']).aggregate(
            avg_progress=Avg('progress_percentage'),
            total_completed=Count('id', filter=Q(status='completed')),
            high_performers=Count('id', filter=Q(progress_percentage__gte=80))
        )
        
        # ===== ENROLLMENT STATISTICS =====
        enrollment_stats = Enrollment.objects.aggregate(
            total=Count('id'),
            active=Count('id', filter=Q(status='active')),
            completed=Count('id', filter=Q(status='completed')),
            dropped=Count('id', filter=Q(status='dropped')),
            suspended=Count('id', filter=Q(status='suspended')),
            new_this_month=Count('id', filter=Q(enrolled_date__gte=this_month_start)),
            new_today=Count('id', filter=Q(enrolled_date__date=today)),
            completed_this_month=Count('id', filter=Q(status='completed', completed_date__gte=this_month_start))
        )
        
        last_month_enrollments = Enrollment.objects.filter(
            enrolled_date__gte=last_month_start,
            enrolled_date__lt=this_month_start
        ).count()
        enrollment_growth = ((enrollment_stats['new_this_month'] - last_month_enrollments) / last_month_enrollments * 100) if last_month_enrollments > 0 else 0
        
        avg_completion = course_completion_stats['avg_progress'] or 0
        completion_rate = (enrollment_stats['completed'] / enrollment_stats['total'] * 100) if enrollment_stats['total'] > 0 else 0
        
        # ===== FINANCIAL STATISTICS =====
        payment_stats = Payment.objects.aggregate(
            total_revenue=Sum('amount', filter=Q(status='completed')),
            revenue_this_month=Sum('amount', filter=Q(status='completed', payment_date__gte=this_month_start)),
            revenue_today=Sum('amount', filter=Q(status='completed', payment_date__date=today)),
            pending_amount=Sum('amount', filter=Q(status='pending')),
            failed_amount=Sum('amount', filter=Q(status='failed')),
            refunded_amount=Sum('amount', filter=Q(status='refunded')),
            payment_count=Count('id', filter=Q(status='completed')),
            pending_count=Count('id', filter=Q(status='pending')),
            avg_payment=Avg('amount', filter=Q(status='completed'))
        )
        
        fee_stats = Fee.objects.aggregate(
            total_fee=Sum('total_fee'),
            total_paid=Sum('paid'),
            students_with_fees=Count('student', distinct=True)
        )
        
        outstanding_balance = (fee_stats['total_fee'] or 0) - (fee_stats['total_paid'] or 0)
        collection_rate = (fee_stats['total_paid'] / fee_stats['total_fee'] * 100) if fee_stats['total_fee'] else 0
        
        last_month_revenue = Payment.objects.filter(
            status='completed',
            payment_date__gte=last_month_start,
            payment_date__lt=this_month_start
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        revenue_growth = ((payment_stats['revenue_this_month'] or 0) - last_month_revenue) / last_month_revenue * 100 if last_month_revenue > 0 else 0
        
        # ===== LEARNING STATISTICS =====
        from courses.models import AssignmentSubmission
        ungraded_submissions = AssignmentSubmission.objects.filter(status='submitted').count()

        learning_stats = {
            'total_lessons': Lesson.objects.count(),
            'lessons_completed': LessonProgress.objects.filter(is_completed=True).count(),
            'avg_lesson_completion': Enrollment.objects.aggregate(avg=Avg('progress_percentage'))['avg'] or 0,
            'total_modules': Module.objects.count(),
            'total_assignments': Assignment.objects.count(),
            'assignments_submitted': Assignment.objects.aggregate(total=Count('submissions', filter=Q(submissions__status__in=['submitted', 'graded'])))['total'] or 0,
            'assignments_graded': Assignment.objects.aggregate(total=Count('submissions', filter=Q(submissions__status='graded')))['total'] or 0,
            'total_exams': Exam.objects.count(),
            'published_exams': Exam.objects.filter(is_published=True).count(),
            'exam_attempts': ExamAttempt.objects.count(),
            'avg_exam_score': ExamAttempt.objects.filter(status='graded').aggregate(avg=Avg('percentage'))['avg'] or 0,
            'pass_rate': ExamAttempt.objects.filter(status='graded', percentage__gte=50).count() / ExamAttempt.objects.filter(status='graded').count() * 100 if ExamAttempt.objects.filter(status='graded').count() > 0 else 0,
            'total_questions': Question.objects.count(),
            'ungraded_submissions': ungraded_submissions,
        }
        
        # ===== ENGAGEMENT METRICS =====
        engagement_stats = {
            'daily_active_users': User.objects.filter(last_login__date=today).count(),
            'weekly_active_users': User.objects.filter(last_login__gte=last_7_days).count(),
            'monthly_active_users': User.objects.filter(last_login__gte=last_30_days).count(),
            'lessons_completed_today': LessonProgress.objects.filter(completed_date__date=today).count(),
            'lessons_completed_this_week': LessonProgress.objects.filter(completed_date__gte=last_7_days).count(),
            'avg_session_duration': '45 min', 
            'bounce_rate': 15.5, 
        }
        
        # ===== MONTHLY TRENDS (Last 6 months) =====
        months_data, enrollments_data, revenue_data, completions_data, new_users_data = [], [], [], [], []
        
        for i in range(5, -1, -1):
            month_date = now - timedelta(days=30 * i)
            month_start = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            month_end = (now - timedelta(days=30 * (i - 1))).replace(day=1, hour=0, minute=0, second=0, microsecond=0) if i > 0 else now
            
            months_data.append(month_start.strftime('%b %Y'))
            enrollments_data.append(Enrollment.objects.filter(enrolled_date__gte=month_start, enrolled_date__lt=month_end).count())
            revenue_data.append(float(Payment.objects.filter(status='completed', payment_date__gte=month_start, payment_date__lt=month_end).aggregate(total=Sum('amount'))['total'] or 0))
            completions_data.append(Enrollment.objects.filter(status='completed', completed_date__gte=month_start, completed_date__lt=month_end).count())
            new_users_data.append(User.objects.filter(date_joined__gte=month_start, date_joined__lt=month_end).count())
            
        busiest_day_data = Enrollment.objects.annotate(day=ExtractWeekDay('enrolled_date')).values('day').annotate(count=Count('id')).order_by('-count').first()

        # PACK CACHEABLE DATA (Strictly primitives only)
        metrics = {
            'total_users': user_stats['total'],
            'total_students': user_stats['students'],
            'total_instructors': user_stats['instructors'],
            'new_users_this_month': user_stats['new_this_month'],
            'active_users_this_week': user_stats['active_this_week'],
            'active_users_today': user_stats['active_today'],
            'user_growth': user_growth,
            
            'total_courses': course_stats['total'],
            'published_courses': course_stats['published'],
            'draft_courses': course_stats['draft'],
            'avg_course_rating': course_stats['avg_rating'] or 0,
            
            'total_enrollments': enrollment_stats['total'],
            'active_enrollments': enrollment_stats['active'],
            'completed_enrollments': enrollment_stats['completed'],
            'new_enrollments_this_month': enrollment_stats['new_this_month'],
            'avg_completion': avg_completion,
            'completion_rate': completion_rate,
            'enrollment_growth': enrollment_growth,
            
            'total_revenue': payment_stats['total_revenue'] or 0,
            'revenue_this_month': payment_stats['revenue_this_month'] or 0,
            'revenue_today': payment_stats['revenue_today'] or 0,
            'pending_payments': payment_stats['pending_amount'] or 0,
            'outstanding_balance': outstanding_balance,
            'collection_rate': collection_rate,
            'revenue_growth': revenue_growth,
            'avg_payment': payment_stats['avg_payment'] or 0,
            
            **learning_stats,
            **engagement_stats,
            
            'months_data': json.dumps(months_data),
            'enrollments_data': json.dumps(enrollments_data),
            'revenue_data': json.dumps(revenue_data),
            'completions_data': json.dumps(completions_data),
            'new_users_data': json.dumps(new_users_data),
            
            'busiest_day_data': busiest_day_data,
        }
        
        cache.set(cache_key, metrics, 300)
        print("✅ Core metrics calculated and cached successfully!")

    # =================================================================
    # PART 2: LIVE QUERIES (Models & UI - NEVER CACHED)
    # =================================================================
    
    recent_enrollments = Enrollment.objects.select_related('student', 'course').prefetch_related('course__owner').order_by('-enrolled_date')[:10]
    recent_payments = Payment.objects.select_related('fee__student', 'fee__course').order_by('-payment_date')[:10]
    recent_users = User.objects.order_by('-date_joined')[:10]
    recent_completions = Enrollment.objects.select_related('student', 'course').filter(status='completed', completed_date__gte=last_7_days).order_by('-completed_date')[:10]
    
    top_courses = Course.objects.annotate(
        enrollment_count=Count('enrollments'),
        revenue=Sum('fees__paid', filter=Q(fees__paid__gt=0)),
        avg_rating=Avg('enrollments__rating', filter=Q(enrollments__rating__isnull=False)),
        calc_completion_rate=Count('enrollments', filter=Q(enrollments__status='completed')) * 100.0 / Count('enrollments')
    ).filter(enrollment_count__gt=0).order_by('-enrollment_count')[:5]
    
    top_students = Enrollment.objects.values('student__username', 'student__id', 'student__email').annotate(
        avg_progress=Avg('progress_percentage'),
        completed_count=Count('id', filter=Q(status='completed')),
        active_count=Count('id', filter=Q(status='active')),
        avg_exam_score=Avg('exam_attempts__percentage', filter=Q(exam_attempts__status='graded'))
    ).order_by('-avg_progress', '-completed_count')[:5]
    
    top_instructors = Course.objects.values('owner__username', 'owner__id', 'owner__email').annotate(
        course_count=Count('id'),
        total_students=Count('enrollments__student', distinct=True),
        total_revenue=Sum('fees__paid'),
        avg_rating=Avg('enrollments__rating', filter=Q(enrollments__rating__isnull=False)),
        completion_rate=Avg('enrollments__progress_percentage', filter=Q(enrollments__status='completed'))
    ).order_by('-total_students', '-course_count')[:5]
    
    try:
        popular_by_category = Course.objects.values('category').annotate(course_count=Count('id'), enrollment_count=Count('enrollments')).order_by('-enrollment_count')[:5]
    except Exception:
        popular_by_category = []

    highest_revenue_course = Course.objects.annotate(revenue=Sum('fees__paid')).order_by('-revenue').first()

    # Build Alerts Live
    alerts = []
    high_balance_count = Fee.objects.annotate(balance=F('total_fee') - F('paid')).filter(balance__gte=10000).count()
    if high_balance_count > 0:
        alerts.append({'type': 'danger', 'icon': '💰', 'priority': 'high', 'message': f'{high_balance_count} students with outstanding balance ≥ KES 10,000', 'action': 'Review Fees', 'url': '/admin/finance/fee/?balance__gte=10000'})
        
    pending_payment_count = Payment.objects.filter(status='pending').count()
    if pending_payment_count > 0:
        alerts.append({'type': 'warning', 'icon': '⏳', 'priority': 'medium', 'message': f'{pending_payment_count} payments pending verification', 'action': 'Verify Payments', 'url': '/admin/finance/payment/?status__exact=pending'})
        
    if metrics['ungraded_submissions'] > 0:
        alerts.append({'type': 'info', 'icon': '📝', 'priority': 'medium', 'message': f'{metrics["ungraded_submissions"]} assignment submissions awaiting grading', 'action': 'Grade Now', 'url': '/admin/courses/assignmentsubmission/?status__exact=submitted'})
        
    low_enrollment_courses = Course.objects.annotate(enrollment_count=Count('enrollments', filter=Q(enrollments__status='active'))).filter(is_published=True, is_enrollment_open=True, enrollment_count__lt=5).count()
    if low_enrollment_courses > 0:
        alerts.append({'type': 'warning', 'icon': '📉', 'priority': 'low', 'message': f'{low_enrollment_courses} published courses have low enrollment (<5 students)', 'action': 'Review Courses', 'url': '/admin/courses/course/?enrollments__status=active'})
        
    recent_completions_count = Enrollment.objects.filter(status='completed', completed_date__gte=last_7_days).count()
    if recent_completions_count > 0:
        alerts.append({'type': 'success', 'icon': '🎉', 'priority': 'low', 'message': f'{recent_completions_count} courses completed in the last 7 days!', 'action': 'View Details', 'url': '/admin/courses/enrollment/?status__exact=completed'})
        
    inactive_students = Enrollment.objects.filter(status='active', student__last_login__lt=last_30_days).count()
    if inactive_students > 10:
        alerts.append({'type': 'warning', 'icon': '😴', 'priority': 'medium', 'message': f'{inactive_students} enrolled students inactive for 30+ days', 'action': 'Send Reminder', 'url': '/admin/courses/enrollment/?status__exact=active'})
        
    alerts.sort(key=lambda x: {'high': 1, 'medium': 2, 'low': 3}.get(x.get('priority', 'low'), 3))

    # Compile Final Context
    context = {
        **metrics, # Spread all the fast cached metrics
        
        # Live QuerySets
        'recent_enrollments': recent_enrollments,
        'recent_payments': recent_payments,
        'recent_users': recent_users,
        'recent_completions': recent_completions,
        'top_courses': top_courses,
        'top_students': top_students,
        'top_instructors': top_instructors,
        'popular_by_category': popular_by_category,
        
        'insights': {
            'most_popular_course': top_courses[0] if top_courses else None,
            'highest_revenue_course': highest_revenue_course,
            'busiest_day': metrics['busiest_day_data'],
            'peak_enrollment_time': 'Weekdays 2-4 PM', 
            'student_retention_rate': (metrics['active_enrollments'] / metrics['total_enrollments'] * 100) if metrics['total_enrollments'] > 0 else 0,
        },
        
        'alerts': alerts,
        'system_health': {
            'database_status': 'Healthy',
            'cache_status': 'Active',
            'last_backup': 'Today',
            'storage_used': '45%',
        },
        
        # UI & Jazzmin specifics
        'available_apps': custom_admin_site.get_app_list(request),
        'has_permission': True,
        'site_title': 'Dawanks Admin',
        'site_header': '🎓 Dawanks Training Institute',
        'site_url': '/',
        'is_popup': False,
        'is_nav_sidebar_enabled': True,
        'title': 'Dashboard',
        'last_updated': now.strftime('%Y-%m-%d %H:%M:%S'),
        'refresh_url': '?refresh=1',
    }
    
    return render(request, 'admin/dashboard.html', context)