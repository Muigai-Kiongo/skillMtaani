from django.shortcuts import render
from courses.models import Course

def landing_page(request):
    """
    Landing page view - shows featured and recent courses, plus basic call to action.
    """
    # Show up to 6 featured, newest published courses
    featured_courses = Course.objects.filter(is_published=True, status='published').order_by('-is_featured', '-created')[:6]
    show_hero = request.GET.get("hero", "1") == "1"  # Example: conditionally show a hero/banner

    # Optionally add a fallback for empty state
    courses_count = Course.objects.filter(is_published=True, status='published').count()

    context = {
        'courses': featured_courses,
        'courses_count': courses_count,
        'page_title': "Dawanks Training Institute",
        'meta_description': "Advance your skills at Dawanks. Explore our newest and most popular courses, learn from expert instructors, and level up your future.",
        'hero_headline': "Shape your skills and career at Dawanks",
        'show_hero': show_hero,
    }
    return render(request, 'landing.html', context)

def about(request):
    """
    About page view - info about Dawanks
    """
    return render(request, 'about.html', {
        'page_title': "About Dawanks Training Institute",
        'meta_description': "Learn more about Dawanks, our mission, vision, and the team behind your learning."
    })

def contact(request):
    """
    Contact page view - for user support inquiries.
    """
    return render(request, 'contact.html', {
        'page_title': "Contact Dawanks Training Institute",
        'meta_description': "How to reach Dawanks. We're here to support your education journey!",
    })

from django.http import HttpResponse

def health_check(request):
    """
    Simple health check endpoint for monitoring.
    """
    return HttpResponse("OK", content_type="text/plain")

from django.http import HttpResponse

def robots_txt(request):
    """
    Outputs robots.txt for SEO and search engine bots.
    """
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /api/",
        "Disallow: /student/",
        "Allow: /",
        "Sitemap: /sitemap.xml",
    ]
    return HttpResponse('\n'.join(lines), content_type="text/plain")


def custom_400(request, exception=None):
    return render(request, '400.html', status=400)

def custom_403(request, exception=None):
    return render(request, '403.html', status=403)

def custom_404(request, exception=None):
    return render(request, '404.html', status=404)

def custom_500(request):
    return render(request, '500.html', status=500)