from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from django.contrib.sitemaps.views import sitemap
from courses.admin import admin_site  # Import custom admin site
from courses.admin_dashboard import admin_dashboard

# Import sitemaps (create these if you don't have them)
# from courses.sitemaps import CourseSitemap, StaticViewSitemap

# Sitemap configuration
# sitemaps = {
#     'courses': CourseSitemap,
#     'static': StaticViewSitemap,
# }

urlpatterns = [
    # ===== ADMIN SECTION =====
    path('admin/', admin_site.urls, name='admin_site'),  # Use custom admin site
    path('admin/dashboard/', admin_dashboard, name='admin_dashboard'),  # Custom dashboard
    
    # Admin shortcuts
    path('admin/quick-stats/', admin_dashboard, name='admin_quick_stats'),
    
    # ===== CORE APPS =====
    # Landing page
    path('', include('core.urls')),  # Home, about, contact, etc.
    
    # Courses - Main app
    path('courses/', include('courses.urls'), name='courses'),
    
    # Student portal
    path('student/', include('students.urls'), name='student_portal'),
    path('my-courses/', include('students.urls')),  # Alias for better UX
    path('dashboard/', RedirectView.as_view(url='/student/dashboard/', permanent=False)),
    
    # Finance & Payments
    path('finance/', include('finance.urls'), name='finance'),
    path('payments/', include('finance.urls')),  # Alias
    path('fees/', include('finance.urls')),  # Alias
    
    # User management
    path('accounts/', include('users.urls'), name='accounts'),
    path('users/', include('users.urls')),  # Keep for backward compatibility
    path('profile/', RedirectView.as_view(url='/accounts/profile/', permanent=False)),
    
    # ===== API ENDPOINTS =====
    path('api/', include([
        path('courses/', include('courses.api_urls')),  # Create this if you have API
       
    ])),
    
    # ===== SEO & UTILITIES =====
    # Sitemap
    # path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    
    # Robots.txt
    path('robots.txt', include('core.urls')),  # Add this to core.urls
    
    # Health check for monitoring
    path('health/', include('core.urls')),  # Add health check view
    
    # ===== REDIRECTS FOR BETTER UX =====
    path('login/', RedirectView.as_view(url='/accounts/login/', permanent=False)),
    path('logout/', RedirectView.as_view(url='/accounts/logout/', permanent=False)),
    path('register/', RedirectView.as_view(url='/accounts/register/', permanent=False)),
    path('signup/', RedirectView.as_view(url='/accounts/register/', permanent=False)),
]

# ===== DEVELOPMENT SETTINGS =====
if settings.DEBUG:
    # Serve media files
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    # Serve static files (only in development)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Django Debug Toolbar (if installed)
    try:
        import debug_toolbar
        urlpatterns += [
            path('__debug__/', include(debug_toolbar.urls)),
        ]
    except ImportError:
        pass
    
    # Silk profiling (if installed)
    try:
        urlpatterns += [
            path('silk/', include('silk.urls', namespace='silk')),
        ]
    except:
        pass

# ===== ERROR HANDLERS =====
# Custom error pages
handler404 = 'core.views.custom_404'
handler500 = 'core.views.custom_500'
handler403 = 'core.views.custom_403'
handler400 = 'core.views.custom_400'