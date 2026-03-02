from users.models import User
from courses.models import Course, Enrollment

def dashboard_stats(request):
    """Provide global stats for sidebar"""
    if request.user.is_authenticated and request.user.is_staff:
        return {
            'total_users': User.objects.count(),
            'published_courses': Course.objects.filter(status='published').count(),
            'active_enrollments': Enrollment.objects.filter(completed_date__isnull=True).count(),
        }
    return {}