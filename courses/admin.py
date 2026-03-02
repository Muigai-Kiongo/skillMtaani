from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse, path
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta
from django.utils.safestring import mark_safe
from .models import (
    Course, Module, Lesson, Resource, 
    Assignment, Exam, Question, 
    Enrollment, LessonProgress,
    AssignmentSubmission, ExamAttempt, Answer
)


# ===== CUSTOM ADMIN SITE WITH DASHBOARD =====

class DawanksAdminSite(admin.AdminSite):
    site_header = "🎓 Dawanks Training Institute"
    site_title = "Dawanks Admin"
    index_title = "Command Center"
    
    def get_urls(self):
        from .admin_dashboard import admin_dashboard
        urls = super().get_urls()
        custom_urls = [
            path('dashboard/', admin_dashboard, name='admin_dashboard'),
        ]
        return custom_urls + urls
    
    def index(self, request, extra_context=None):
        """Override default index to redirect to custom dashboard"""
        from django.shortcuts import redirect
        return redirect('admin:admin_dashboard')


# Create custom admin site instance
admin_site = DawanksAdminSite(name='admin')


# ===== INLINE ADMIN CLASSES =====

class ModuleInline(admin.StackedInline):
    model = Module
    extra = 0
    fields = [('title', 'order'), ('duration_hours', 'is_published'), 'description']
    classes = ['collapse']
    show_change_link = True


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0
    fields = ['title', 'lesson_type', 'order', 'duration_minutes', 'is_published', 'is_preview']
    ordering = ['order']
    show_change_link = True
    classes = ['collapse']


class ResourceInline(admin.TabularInline):
    model = Resource
    extra = 0
    fields = ['title', 'resource_type', 'file']
    fk_name = 'course'
    classes = ['collapse']


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fields = [
        'question_text', 
        ('question_type', 'points', 'order'),
        ('option_a', 'option_b'),
        ('option_c', 'option_d'),
        'correct_answer',
        'explanation'
    ]
    ordering = ['order']
    classes = ['collapse']


class AssignmentInline(admin.TabularInline):
    model = Assignment
    extra = 0
    fields = ['title', 'max_score', 'passing_score', 'due_days_after_start']
    show_change_link = True
    classes = ['collapse']


class ExamInline(admin.TabularInline):
    model = Exam
    extra = 0
    fields = ['title', 'exam_type', 'duration_minutes', 'max_score', 'is_published']
    show_change_link = True
    classes = ['collapse']


# ===== COURSE ADMIN =====

@admin.register(Course, site=admin_site)
class CourseAdmin(admin.ModelAdmin):
    list_display = [
        'course_badge', 'owner', 'price_tag', 'duration_info',
        'enrollment_stats', 'revenue_estimate', 'status_badge', 
        'enrollment_badge', 'created_date'
    ]
    list_filter = ['status', 'difficulty', 'is_published', 'is_enrollment_open', 'created','enrollments__status',]
    search_fields = ['title', 'description', 'owner__username', 'owner__email']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = [
        'created', 'updated', 
        'analytics_dashboard', 'revenue_analytics'
    ]
    inlines = [ModuleInline, ExamInline, ResourceInline]
    list_per_page = 25
    date_hierarchy = 'created'
    
    fieldsets = (
        ('📚 Course Information', {
            'fields': (
                'title', 'slug', 'owner',
                'short_description', 'description', 
                'thumbnail'
            )
        }),
        ('💰 Pricing & Duration', {
            'fields': (
                ('price', 'duration_weeks', 'total_hours'),
                'difficulty'
            ),
            'classes': ('wide',)
        }),
        ('📖 Course Content', {
            'fields': (
                'prerequisites', 
                'what_you_learn', 
                'requirements', 
                'target_audience'
            ),
            'classes': ('collapse',)
        }),
        ('👥 Enrollment Configuration', {
            'fields': (
                ('max_students', 'is_enrollment_open'),
                ('enrollment_start_date', 'enrollment_end_date')
            ),
            'classes': ('wide',)
        }),
        ('⚙️ Status & Publishing', {
            'fields': (
                ('status', 'is_published'),
            )
        }),
        ('📊 Analytics Dashboard', {
            'fields': ('analytics_dashboard', 'revenue_analytics'),
            'classes': ('wide',)
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def course_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 50px; height: 50px; background: linear-gradient(135deg, #3b82f6, #2563eb); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 20px; font-weight: bold;">📖</div>'
            '<div><strong style="font-size: 14px;">{}</strong><br>'
            '<small style="color: #64748b;">ID: {}</small></div>'
            '</div>',
            obj.title[:40] + '...' if len(obj.title) > 40 else obj.title,
            obj.id
        )
    course_badge.short_description = 'Course'
    
    def price_tag(self, obj):
        # Format the number in Python first
        formatted_price = "{:,.0f}".format(obj.price)
        return format_html(
            '<div style="background: linear-gradient(135deg, #10b981, #059669); color: white; padding: 8px 16px; border-radius: 8px; text-align: center; font-weight: bold; box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3);">'
                '<div style="font-size: 18px;">KES {0}</div>'
                '<div style="font-size: 10px; opacity: 0.9;">Course Fee</div>'
            '</div>',
            formatted_price
        )
    price_tag.short_description = '💰 Price'
    price_tag.admin_order_field = 'price'
    
    def duration_info(self, obj):
        return format_html(
            '<div style="text-align: center;">'
            '<div style="font-size: 20px; font-weight: bold; color: #3b82f6;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">WEEKS</div>'
            '<div style="font-size: 14px; color: #64748b; margin-top: 4px;">{} hrs total</div>'
            '</div>',
            obj.duration_weeks,
            obj.total_hours
        )
    duration_info.short_description = '⏱️ Duration'
    
    def enrollment_stats(self, obj):
        total = obj.enrollments.count()
        if total == 0:
            return mark_safe('<span style="color: #9ca3af;">No enrollments</span>')
            
        completed = obj.enrollments.filter(status='completed').count()
        active = obj.enrollments.filter(status='active').count()
        percentage = (completed / total) * 100
        
        # FIX: Format the percentage string in Python to avoid the 'f' code error
        formatted_pct = "{:.1f}".format(percentage)
        
        color = "#10b981" if percentage >= 70 else "#3b82f6" if percentage >= 30 else "#ef4444"
        
        return format_html(
            '<div style="min-width: 150px;">'
                '<div style="display: flex; justify-content: space-between; margin-bottom: 4px;">'
                    '<span style="font-size: 11px; color: #64748b;">ACTIVE</span>'
                    '<span style="font-weight: bold; color: #3b82f6;">{0}</span>'
                '</div>'
                '<div style="display: flex; justify-content: space-between; margin-bottom: 4px;">'
                    '<span style="font-size: 11px; color: #64748b;">COMPLETED</span>'
                    '<span style="font-weight: bold; color: #10b981;">{1}</span>'
                '</div>'
                '<div style="width: 100%; background: #e5e7eb; height: 6px; border-radius: 3px; overflow: hidden;">'
                    '<div style="width: {2}%; background: {3}; height: 100%;"></div>'
                '</div>'
                '<div style="text-align: center; font-size: 10px; color: #64748b; margin-top: 2px;">{4}% completion rate</div>'
            '</div>',
            active,        # {0}
            completed,     # {1}
            percentage,    # {2}
            color,         # {3}
            formatted_pct  # {4} - Passed as a simple string
        )
    enrollment_stats.short_description = '👥 Enrollments'
    
    def revenue_estimate(self, obj):
        # Calculate revenue in Python
        total_enrollments = obj.enrollments.count()
        estimated_revenue = total_enrollments * obj.price
        
        # FIX: Format the number with commas in Python first
        formatted_revenue = "{:,.0f}".format(estimated_revenue)
        
        return format_html(
            '<div style="background: linear-gradient(135deg, #8b5cf6, #7c3aed); color: white; padding: 8px 12px; border-radius: 8px; text-align: center; min-width: 120px;">'
                '<div style="font-size: 16px; font-weight: bold;">KES {0}</div>'
                '<div style="font-size: 10px; opacity: 0.9;">{1} enrollments</div>'
            '</div>',
            formatted_revenue, # {0}
            total_enrollments  # {1}
        )
    revenue_estimate.short_description = '💵 Revenue'
    
    def status_badge(self, obj):
        colors = {
            'draft': '#64748b',
            'published': '#10b981',
            'archived': '#ef4444'
        }
        icons = {
            'draft': '📝',
            'published': '✅',
            'archived': '📦'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 6px 14px; '
            'border-radius: 16px; font-size: 11px; font-weight: bold; '
            'text-transform: uppercase; display: inline-flex; align-items: center; gap: 4px;">'
            '{} {}'
            '</span>',
            colors.get(obj.status, '#64748b'),
            icons.get(obj.status, '❓'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def enrollment_badge(self, obj):
        if obj.is_enrollment_open:
            # Option A: Use format_html with an argument
            return format_html(
                '<span style="color: {0}; font-weight: bold; display: flex; align-items: center; gap: 4px;">🟢 OPEN</span>',
                "#10b981"
            )
        # Option B: Use mark_safe for a simple string with no dynamic parts
        return mark_safe('<span style="color: #ef4444; font-weight: bold; display: flex; align-items: center; gap: 4px;">🔴 CLOSED</span>')
    enrollment_badge.short_description = 'Enrollment'
    
    def created_date(self, obj):
        return format_html(
            '<div style="font-size: 12px;">{}</div>',
            obj.created.strftime('%b %d, %Y')
        )
    created_date.short_description = '📅 Created'
    created_date.admin_order_field = 'created'
    
    def analytics_dashboard(self, obj):
        total_enrollments = obj.enrollments.count()
        active_enrollments = obj.enrollments.filter(status='active').count()
        completed_enrollments = obj.enrollments.filter(status='completed').count()
        dropped_enrollments = obj.enrollments.filter(status='dropped').count()
        
        total_modules = obj.modules.count()
        total_lessons = Lesson.objects.filter(module__course=obj).count()
        total_resources = Resource.objects.filter(course=obj).count()
        total_exams = obj.exams.count()
        
        avg_progress = obj.enrollments.filter(status='active').aggregate(
            avg=Avg('progress_percentage')
        )['avg'] or 0
        
        certificates_issued = obj.enrollments.filter(certificate_issued=True).count()
        
        return format_html(
            '<div style="background: #f8fafc; padding: 20px; border-radius: 12px; border: 2px solid #e2e8f0;">'
            
            '<h3 style="margin: 0 0 16px 0; color: #1e293b; font-size: 16px; border-bottom: 2px solid #3b82f6; padding-bottom: 8px;">📊 Enrollment Analytics</h3>'
            '<div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 20px;">'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center; border-left: 4px solid #3b82f6;">'
            '<div style="font-size: 24px; font-weight: bold; color: #3b82f6;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">TOTAL</div>'
            '</div>'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center; border-left: 4px solid #10b981;">'
            '<div style="font-size: 24px; font-weight: bold; color: #10b981;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">ACTIVE</div>'
            '</div>'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center; border-left: 4px solid #8b5cf6;">'
            '<div style="font-size: 24px; font-weight: bold; color: #8b5cf6;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">COMPLETED</div>'
            '</div>'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center; border-left: 4px solid #ef4444;">'
            '<div style="font-size: 24px; font-weight: bold; color: #ef4444;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">DROPPED</div>'
            '</div>'
            
            '</div>'
            
            '<h3 style="margin: 0 0 16px 0; color: #1e293b; font-size: 16px; border-bottom: 2px solid #10b981; padding-bottom: 8px;">📚 Course Content</h3>'
            '<div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 20px;">'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 20px; font-weight: bold; color: #3b82f6;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">MODULES</div>'
            '</div>'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 20px; font-weight: bold; color: #10b981;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">LESSONS</div>'
            '</div>'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 20px; font-weight: bold; color: #f59e0b;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">RESOURCES</div>'
            '</div>'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 20px; font-weight: bold; color: #ef4444;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">EXAMS</div>'
            '</div>'
            
            '</div>'
            
            '<h3 style="margin: 0 0 16px 0; color: #1e293b; font-size: 16px; border-bottom: 2px solid #8b5cf6; padding-bottom: 8px;">📈 Performance Metrics</h3>'
            '<div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;">'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 20px; font-weight: bold; color: #8b5cf6;">{:.1f}%</div>'
            '<div style="font-size: 11px; color: #64748b;">AVG PROGRESS</div>'
            '</div>'
            
            '<div style="background: white; padding: 12px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 20px; font-weight: bold; color: #f59e0b;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">CERTIFICATES</div>'
            '</div>'
            
            '</div>'
            '</div>',
            total_enrollments, active_enrollments, completed_enrollments, dropped_enrollments,
            total_modules, total_lessons, total_resources, total_exams,
            avg_progress, certificates_issued
        )
    analytics_dashboard.short_description = 'Course Analytics'
    
    def revenue_analytics(self, obj):
        total_enrollments = obj.enrollments.count()
        total_revenue = total_enrollments * float(obj.price)
        
        return format_html(
            '<div style="background: linear-gradient(135deg, #10b981, #059669); padding: 20px; border-radius: 12px; color: white;">'
            '<h3 style="margin: 0 0 16px 0; font-size: 18px;">💰 Revenue Overview</h3>'
            '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">'
            
            '<div style="background: rgba(255,255,255,0.2); padding: 16px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 28px; font-weight: bold;">KES {:,.0f}</div>'
            '<div style="font-size: 12px; opacity: 0.9;">TOTAL REVENUE</div>'
            '</div>'
            
            '<div style="background: rgba(255,255,255,0.2); padding: 16px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 28px; font-weight: bold;">{}</div>'
            '<div style="font-size: 12px; opacity: 0.9;">ENROLLMENTS</div>'
            '</div>'
            
            '<div style="background: rgba(255,255,255,0.2); padding: 16px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 28px; font-weight: bold;">KES {:,.0f}</div>'
            '<div style="font-size: 12px; opacity: 0.9;">PER STUDENT</div>'
            '</div>'
            
            '</div>'
            '</div>',
            total_revenue, total_enrollments, obj.price
        )
    revenue_analytics.short_description = 'Revenue Analytics'
    
    actions = ['publish_courses', 'unpublish_courses', 'open_enrollment', 'close_enrollment', 'archive_courses']
    
    def publish_courses(self, request, queryset):
        updated = queryset.update(is_published=True, status='published')
        self.message_user(request, f'✅ {updated} courses published successfully.')
    publish_courses.short_description = '✅ Publish selected courses'
    
    def unpublish_courses(self, request, queryset):
        updated = queryset.update(is_published=False, status='draft')
        self.message_user(request, f'📝 {updated} courses unpublished.')
    unpublish_courses.short_description = '📝 Unpublish selected courses'
    
    def open_enrollment(self, request, queryset):
        updated = queryset.update(is_enrollment_open=True)
        self.message_user(request, f'🟢 Enrollment opened for {updated} courses.')
    open_enrollment.short_description = '🟢 Open enrollment'
    
    def close_enrollment(self, request, queryset):
        updated = queryset.update(is_enrollment_open=False)
        self.message_user(request, f'🔴 Enrollment closed for {updated} courses.')
    close_enrollment.short_description = '🔴 Close enrollment'
    
    def archive_courses(self, request, queryset):
        updated = queryset.update(status='archived', is_published=False, is_enrollment_open=False)
        self.message_user(request, f'📦 {updated} courses archived.')
    archive_courses.short_description = '📦 Archive selected courses'


# ===== MODULE ADMIN =====

@admin.register(Module, site=admin_site)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['module_badge', 'course', 'order_badge', 'lesson_stats', 'duration_badge', 'status_badge']
    list_filter = ['is_published', 'course', 'created']
    search_fields = ['title', 'description', 'course__title']
    inlines = [LessonInline]
    list_per_page = 30
    readonly_fields = ['created', 'updated']
    
    fieldsets = (
        ('📑 Module Information', {
            'fields': ('course', 'title', 'description', 'order')
        }),
        ('⏱️ Configuration', {
            'fields': (('duration_hours', 'is_published'),)
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def module_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #f59e0b, #d97706); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 16px; font-weight: bold;">📑</div>'
            '<div><strong>{}</strong></div>'
            '</div>',
            obj.title[:40] + '...' if len(obj.title) > 40 else obj.title
        )
    module_badge.short_description = 'Module'
    
    def order_badge(self, obj):
        return format_html(
            '<div style="background: #3b82f6; color: white; width: 40px; height: 40px; '
            'border-radius: 50%; display: flex; align-items: center; justify-content: center; '
            'font-size: 18px; font-weight: bold;">{}</div>',
            obj.order
        )
    order_badge.short_description = '#'
    order_badge.admin_order_field = 'order'
    
    def lesson_stats(self, obj):
        total = obj.lessons.count()
        published = obj.lessons.filter(is_published=True).count()
        
        return format_html(
            '<div style="text-align: center;">'
            '<div style="font-size: 20px; font-weight: bold; color: #10b981;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">{} published</div>'
            '</div>',
            total, published
        )
    lesson_stats.short_description = '📚 Lessons'
    
    def duration_badge(self, obj):
        return format_html(
            '<div style="background: #8b5cf6; color: white; padding: 8px 16px; '
            'border-radius: 8px; text-align: center; font-weight: bold;">'
            '<div style="font-size: 16px;">{} hrs</div>'
            '</div>',
            obj.duration_hours
        )
    duration_badge.short_description = '⏱️ Duration'
    
    def status_badge(self, obj):
        if obj.course.status == 'published':
            # Use mark_safe for strings that don't need formatting variables
            return mark_safe('<span style="color: #10b981; font-weight: bold;">✅ Live</span>')
        
        return mark_safe('<span style="color: #ef4444; font-weight: bold;">❌ Draft</span>')
    status_badge.short_description = 'Status'


# ... (continuing from Part 1)

# ===== LESSON ADMIN =====

@admin.register(Lesson, site=admin_site)
class LessonAdmin(admin.ModelAdmin):
    list_display = [
        'lesson_badge', 'module', 'type_badge', 
        'duration_minutes', 'order', 'preview_badge', 'published_badge'
    ]
    list_filter = ['lesson_type', 'is_published', 'is_preview', 'module__course']
    search_fields = ['title', 'module__title', 'content']
    inlines = [AssignmentInline]
    list_per_page = 50
    readonly_fields = ['created', 'updated']
    
    fieldsets = (
        ('📄 Lesson Information', {
            'fields': ('module', 'title', 'lesson_type', 'order')
        }),
        ('📝 Content', {
            'fields': ('content', 'video_url')
        }),
        ('⚙️ Settings', {
            'fields': (('duration_minutes', 'is_published', 'is_preview'),)
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def lesson_badge(self, obj):
        icons = {
            'video': '🎥',
            'reading': '📖',
            'quiz': '❓',
            'assignment': '📝',
            'live': '🔴'
        }
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="font-size: 24px;">{}</div>'
            '<div><strong>{}</strong></div>'
            '</div>',
            icons.get(obj.lesson_type, '📄'),
            obj.title[:40] + '...' if len(obj.title) > 40 else obj.title
        )
    lesson_badge.short_description = 'Lesson'
    
    def type_badge(self, obj):
        colors = {
            'video': '#3b82f6',
            'reading': '#10b981',
            'quiz': '#f59e0b',
            'assignment': '#ef4444',
            'live': '#8b5cf6'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">{}</span>',
            colors.get(obj.lesson_type, '#9ca3af'),
            obj.get_lesson_type_display()
        )
    type_badge.short_description = 'Type'
    
    def preview_badge(self, obj):
        if obj.is_preview:
            return format_html(
                '<span style="background: {0}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">🔓 Preview</span>',
                "#10b981"  # Pass the green color as an argument {0}
            )
        # Use mark_safe for a simple string with no placeholders
        return mark_safe('<span style="color: #9ca3af; font-size: 11px;">🔒 Locked</span>')
    preview_badge.short_description = 'Access'
    
    def published_badge(self, obj):
        if obj.is_published:
            # Use mark_safe for strings with no placeholders {}
            return mark_safe('<span style="color: #10b981; font-weight: bold;">✅ Published</span>')
        
        return mark_safe('<span style="color: #ef4444; font-weight: bold;">❌ Draft</span>')
    published_badge.short_description = 'Published'


# ===== RESOURCE ADMIN =====

@admin.register(Resource, site=admin_site)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['resource_badge', 'resource_type_badge', 'associated_with', 'file_size_display', 'created']
    list_filter = ['resource_type', 'created']
    search_fields = ['title', 'description', 'course__title']
    list_per_page = 30
    
    fieldsets = (
        ('📎 Resource Information', {
            'fields': ('title', 'description', 'resource_type')
        }),
        ('📂 File & Association', {
            'fields': ('file', 'file_size', 'course', 'module', 'lesson')
        }),
    )
    
    def resource_badge(self, obj):
        icons = {
            'pdf': '📕',
            'document': '📄',
            'presentation': '📊',
            'spreadsheet': '📈',
            'code': '💻',
            'other': '📎'
        }
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="font-size: 24px;">{}</div>'
            '<div><strong>{}</strong></div>'
            '</div>',
            icons.get(obj.resource_type, '📎'),
            obj.title[:40] + '...' if len(obj.title) > 40 else obj.title
        )
    resource_badge.short_description = 'Resource'
    
    def resource_type_badge(self, obj):
        colors = {
            'pdf': '#ef4444',
            'document': '#3b82f6',
            'presentation': '#f59e0b',
            'spreadsheet': '#10b981',
            'code': '#8b5cf6',
            'other': '#9ca3af'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">{}</span>',
            colors.get(obj.resource_type, '#9ca3af'),
            obj.get_resource_type_display()
        )
    resource_type_badge.short_description = 'Type'
    
    def associated_with(self, obj):
        if obj.lesson:
            return format_html('<small>📄 Lesson: <strong>{}</strong></small>', obj.lesson.title)
        elif obj.module:
            return format_html('<small>📑 Module: <strong>{}</strong></small>', obj.module.title)
        elif obj.course:
            return format_html('<small>📚 Course: <strong>{}</strong></small>', obj.course.title)
        return '-'
    associated_with.short_description = 'Associated With'
    
    def file_size_display(self, obj):
        if obj.file_size:
            if obj.file_size < 1024:
                size = f"{obj.file_size} KB"
                color = '#10b981'
            else:
                size = f"{obj.file_size / 1024:.1f} MB"
                color = '#f59e0b' if obj.file_size < 10240 else '#ef4444'
            
            return format_html(
                '<span style="color: {}; font-weight: bold;">{}</span>',
                color, size
            )
        return "N/A"
    file_size_display.short_description = 'Size'


# ===== ENROLLMENT ADMIN =====

@admin.register(Enrollment, site=admin_site)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = [
        'student_badge', 'course', 'status_badge', 
        'progress_bar', 'enrolled_date', 'certificate_badge'
    ]
    list_filter = ['status', 'certificate_issued', 'enrolled_date', 'course']
    search_fields = ['student__username', 'student__email', 'course__title']
    readonly_fields = ['enrolled_date', 'progress_percentage']
    list_per_page = 30
    date_hierarchy = 'enrolled_date'
    
    fieldsets = (
        ('👤 Enrollment Details', {
            'fields': (('student', 'course'), 'status')
        }),
        ('📅 Dates', {
            'fields': (
                'enrolled_date', 'start_date', 
                'expected_completion_date', 'completed_date'
            )
        }),
        ('📊 Progress', {
            'fields': ('progress_percentage', 'last_accessed')
        }),
        ('🎓 Certificate', {
            'fields': (('certificate_issued', 'certificate_date'),)
        }),
    )
    
    def student_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #3b82f6, #2563eb); '
            'border-radius: 50%; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 16px; font-weight: bold;">{}</div>'
            '<div><strong>{}</strong><br><small style="color: #64748b;">{}</small></div>'
            '</div>',
            obj.student.username[0].upper(),
            obj.student.username,
            obj.student.email
        )
    student_badge.short_description = 'Student'
    
    def status_badge(self, obj):
        colors = {
            'active': '#10b981',
            'completed': '#3b82f6',
            'dropped': '#ef4444',
            'suspended': '#f59e0b'
        }
        icons = {
            'active': '🟢',
            'completed': '✅',
            'dropped': '🔴',
            'suspended': '⏸️'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 6px 14px; '
            'border-radius: 16px; font-size: 11px; font-weight: bold; '
            'text-transform: uppercase; display: inline-flex; align-items: center; gap: 4px;">'
            '{} {}'
            '</span>',
            colors.get(obj.status, '#9ca3af'),
            icons.get(obj.status, '❓'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def progress_bar(self, obj):
        progress = float(obj.progress_percentage)
        color = "#10b981" if progress >= 100 else "#3b82f6"
        
        return format_html(
            '<div style="width: 150px;">'
                '<div style="display: flex; justify-content: space-between; margin-bottom: 4px;">'
                    '<span style="font-size: 11px; color: #64748b;">PROGRESS</span>'
                    '<span style="font-size: 11px; font-weight: bold; color: {0};">{1}%</span>'
                '</div>'
                '<div style="width: 100%; background: #e5e7eb; border-radius: 10px; overflow: hidden; height: 8px;">'
                    '<div style="width: {2}%; background: {3}; height: 100%;"></div>'
                '</div>'
            '</div>',
            color,
            int(progress), # Cast to int here to remove decimals
            progress,
            color
        )
    progress_bar.short_description = 'Progress'
    
    def certificate_badge(self, obj):
        if obj.certificate_issued:
            return format_html(
                '<span style="background: {0}; color: white; padding: 6px 14px; border-radius: 16px; font-size: 11px; font-weight: bold; text-transform: uppercase;">📜 Issued</span>',
                "#10b981" # Pass the color as an argument
            )
        # For a simple string with no dynamic variables, mark_safe is cleaner
        return mark_safe('<span style="color: #9ca3af; font-size: 11px;">⏳ Pending</span>')
    certificate_badge.short_description = 'Certificate'
    
    actions = ['issue_certificates', 'mark_completed', 'activate_enrollments']
    
    def issue_certificates(self, request, queryset):
        count = 0
        for enrollment in queryset:
            if enrollment.issue_certificate():
                count += 1
        self.message_user(request, f'🎓 {count} certificates issued.')
    issue_certificates.short_description = '🎓 Issue certificates'
    
    def mark_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'✅ {updated} enrollments marked as completed.')
    mark_completed.short_description = '✅ Mark as completed'
    
    def activate_enrollments(self, request, queryset):
        updated = queryset.update(status='active')
        self.message_user(request, f'🟢 {updated} enrollments activated.')
    activate_enrollments.short_description = '🟢 Activate enrollments'


# ===== ASSIGNMENT ADMIN =====

@admin.register(Assignment, site=admin_site)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['assignment_badge', 'lesson', 'score_info', 'deadline_info', 'late_submission_badge']
    list_filter = ['allow_late_submission', 'lesson__module__course']
    search_fields = ['title', 'description', 'lesson__title']
    list_per_page = 30
    readonly_fields = ['created', 'updated']
    
    fieldsets = (
        ('📝 Assignment Details', {
            'fields': ('lesson', 'title', 'description', 'instructions')
        }),
        ('🎯 Scoring', {
            'fields': (('max_score', 'passing_score'),)
        }),
        ('⏰ Deadline', {
            'fields': (('due_days_after_start', 'allow_late_submission'),)
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def assignment_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #ef4444, #dc2626); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 20px; font-weight: bold;">📝</div>'
            '<div><strong>{}</strong></div>'
            '</div>',
            obj.title[:40] + '...' if len(obj.title) > 40 else obj.title
        )
    assignment_badge.short_description = 'Assignment'
    
    def score_info(self, obj):
        return format_html(
            '<div style="text-align: center;">'
            '<div style="font-size: 18px; font-weight: bold; color: #3b82f6;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">Max Score</div>'
            '<div style="font-size: 14px; color: #10b981; margin-top: 4px;">{} to pass</div>'
            '</div>',
            obj.max_score, obj.passing_score
        )
    score_info.short_description = '🎯 Scoring'
    
    def deadline_info(self, obj):
        return format_html(
            '<div style="background: #f59e0b; color: white; padding: 8px 12px; border-radius: 8px; text-align: center;">'
            '<div style="font-size: 18px; font-weight: bold;">{}</div>'
            '<div style="font-size: 10px; opacity: 0.9;">DAYS</div>'
            '</div>',
            obj.due_days_after_start
        )
    deadline_info.short_description = '⏰ Deadline'
    
    def late_submission_badge(self, obj):
        if obj.allow_late_submission:
            return format_html('<span style="color: #10b981; font-weight: bold;">✅ Allowed</span>')
        return format_html('<span style="color: #ef4444; font-weight: bold;">❌ Not Allowed</span>')
    late_submission_badge.short_description = 'Late Submission'


# ===== EXAM ADMIN =====

@admin.register(Exam, site=admin_site)
class ExamAdmin(admin.ModelAdmin):
    list_display = ['exam_badge', 'course', 'type_badge', 'duration_badge', 'score_info', 'attempts_info', 'published_badge']
    list_filter = ['exam_type', 'is_published', 'course']
    search_fields = ['title', 'description', 'course__title']
    inlines = [QuestionInline]
    list_per_page = 30
    readonly_fields = ['created', 'updated']
    
    fieldsets = (
        ('📋 Exam Information', {
            'fields': ('course', 'module', 'title', 'description', 'exam_type')
        }),
        ('⏱️ Duration & Scoring', {
            'fields': (
                ('duration_minutes', 'max_score', 'passing_score'),
                'max_attempts'
            )
        }),
        ('⚙️ Settings', {
            'fields': ('is_published',)
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def exam_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #8b5cf6, #7c3aed); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 20px; font-weight: bold;">📋</div>'
            '<div><strong>{}</strong></div>'
            '</div>',
            obj.title[:40] + '...' if len(obj.title) > 40 else obj.title
        )
    exam_badge.short_description = 'Exam'
    
    def type_badge(self, obj):
        colors = {
            'quiz': '#f59e0b',
            'midterm': '#3b82f6',
            'final': '#ef4444',
            'assessment': '#10b981'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">{}</span>',
            colors.get(obj.exam_type, '#9ca3af'),
            obj.get_exam_type_display()
        )
    type_badge.short_description = 'Type'
    
    def duration_badge(self, obj):
        return format_html(
            '<div style="background: #06b6d4; color: white; padding: 8px 12px; border-radius: 8px; text-align: center; font-weight: bold;">'
            '<div style="font-size: 16px;">{} min</div>'
            '</div>',
            obj.duration_minutes
        )
    duration_badge.short_description = '⏱️ Duration'
    
    def score_info(self, obj):
        return format_html(
            '<div style="text-align: center;">'
            '<div style="font-size: 18px; font-weight: bold; color: #3b82f6;">{}</div>'
            '<div style="font-size: 11px; color: #64748b;">Max Score</div>'
            '<div style="font-size: 14px; color: #10b981; margin-top: 4px;">{} to pass</div>'
            '</div>',
            obj.max_score, obj.passing_score
        )
    score_info.short_description = '🎯 Scoring'
    
    def attempts_info(self, obj):
        return format_html(
            '<div style="background: #f59e0b; color: white; padding: 8px 12px; border-radius: 50%; '
            'width: 50px; height: 50px; display: flex; align-items: center; justify-content: center; '
            'font-size: 20px; font-weight: bold;">{}</div>',
            obj.max_attempts
        )
    attempts_info.short_description = '🔄 Attempts'
    
    def published_badge(self, obj):
        if obj.is_published:
            return format_html('<span style="color: #10b981; font-weight: bold;">✅ Published</span>')
        return format_html('<span style="color: #ef4444; font-weight: bold;">❌ Draft</span>')
    published_badge.short_description = 'Status'


# ===== QUESTION ADMIN =====

@admin.register(Question, site=admin_site)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question_preview', 'exam', 'type_badge', 'points_badge', 'order_badge']
    list_filter = ['question_type', 'exam__course']
    search_fields = ['question_text', 'exam__title']
    list_per_page = 50
    
    fieldsets = (
        ('❓ Question', {
            'fields': ('exam', 'question_text', 'question_type', 'points', 'order')
        }),
        ('📝 Options (for Multiple Choice)', {
            'fields': ('option_a', 'option_b', 'option_c', 'option_d'),
            'classes': ('collapse',)
        }),
        ('✅ Answer', {
            'fields': ('correct_answer', 'explanation')
        }),
    )
    
    def question_preview(self, obj):
        preview = obj.question_text[:80] + '...' if len(obj.question_text) > 80 else obj.question_text
        return format_html(
            '<div style="max-width: 400px;"><strong>{}</strong></div>',
            preview
        )
    question_preview.short_description = 'Question'
    
    def type_badge(self, obj):
        colors = {
            'multiple_choice': '#3b82f6',
            'true_false': '#10b981',
            'short_answer': '#f59e0b',
            'essay': '#ef4444'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">{}</span>',
            colors.get(obj.question_type, '#9ca3af'),
            obj.get_question_type_display()
        )
    type_badge.short_description = 'Type'
    
    def points_badge(self, obj):
        return format_html(
            '<div style="background: #8b5cf6; color: white; padding: 6px 12px; border-radius: 50%; '
            'width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; '
            'font-size: 16px; font-weight: bold;">{}</div>',
            obj.points
        )
    points_badge.short_description = 'Points'
    
    def order_badge(self, obj):
        return format_html(
            '<div style="background: #3b82f6; color: white; padding: 4px 10px; border-radius: 12px; '
            'font-size: 12px; font-weight: bold;">#{}</div>',
            obj.order
        )
    order_badge.short_description = 'Order'


# ===== LESSON PROGRESS ADMIN =====

@admin.register(LessonProgress, site=admin_site)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ['student_info', 'lesson', 'completion_badge', 'time_spent_display', 'completed_date']
    list_filter = ['is_completed', 'enrollment__course', 'lesson__lesson_type']
    search_fields = ['enrollment__student__username', 'lesson__title']
    list_per_page = 50
    readonly_fields = ['created', 'updated']
    
    fieldsets = (
        ('👤 Student & Lesson', {
            'fields': ('enrollment', 'lesson')
        }),
        ('📊 Progress', {
            'fields': (('is_completed', 'completed_date'), 'time_spent_minutes', 'last_position')
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def student_info(self, obj):
        return format_html(
            '<div><strong>{}</strong><br><small style="color: #64748b;">{}</small></div>',
            obj.enrollment.student.username,
            obj.enrollment.course.title[:30]
        )
    student_info.short_description = 'Student'
    
    def completion_badge(self, obj):
        if obj.is_completed:
            return format_html(
                '<span style="background: #10b981; color: white; padding: 4px 12px; '
                'border-radius: 12px; font-size: 11px; font-weight: bold;">✅ COMPLETED</span>'
            )
        return format_html(
            '<span style="background: #f59e0b; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold;">⏳ IN PROGRESS</span>'
        )
    completion_badge.short_description = 'Status'
    
    def time_spent_display(self, obj):
        hours = obj.time_spent_minutes // 60
        minutes = obj.time_spent_minutes % 60
        
        if hours > 0:
            time_str = f"{hours}h {minutes}m"
        else:
            time_str = f"{minutes}m"
        
        return format_html(
            '<div style="text-align: center; font-weight: bold; color: #3b82f6;">{}</div>',
            time_str
        )
    time_spent_display.short_description = '⏱️ Time Spent'


# ===== ASSIGNMENT SUBMISSION ADMIN =====

@admin.register(AssignmentSubmission, site=admin_site)
class AssignmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ['submission_badge', 'assignment', 'student_info', 'status_badge', 'score_display', 'submitted_date']
    list_filter = ['status', 'assignment__lesson__module__course', 'submitted_date']
    search_fields = ['enrollment__student__username', 'assignment__title']
    list_per_page = 30
    readonly_fields = ['created', 'updated']
    
    fieldsets = (
        ('📝 Submission Details', {
            'fields': ('enrollment', 'assignment', 'attempt_number', 'status')
        }),
        ('📄 Content', {
            'fields': ('submission_text', 'submission_file')
        }),
        ('🎯 Grading', {
            'fields': (('score', 'graded_by'), 'feedback', ('submitted_date', 'graded_date'))
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def submission_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #3b82f6, #2563eb); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 20px;">📄</div>'
            '<div><strong>Submission #{}</strong></div>'
            '</div>',
            obj.id
        )
    submission_badge.short_description = 'Submission'
    
    def student_info(self, obj):
        return format_html(
            '<div><strong>{}</strong><br><small style="color: #64748b;">{}</small></div>',
            obj.enrollment.student.username,
            obj.enrollment.student.email
        )
    student_info.short_description = 'Student'
    
    def status_badge(self, obj):
        colors = {
            'draft': '#64748b',
            'submitted': '#f59e0b',
            'graded': '#10b981',
            'returned': '#3b82f6'
        }
        icons = {
            'draft': '📝',
            'submitted': '📤',
            'graded': '✅',
            'returned': '🔄'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">'
            '{} {}'
            '</span>',
            colors.get(obj.status, '#9ca3af'),
            icons.get(obj.status, '❓'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def score_display(self, obj):
        if obj.score is not None:
            percentage = (obj.score / obj.assignment.max_score) * 100
            color = '#10b981' if obj.is_passed else '#ef4444'
            
            return format_html(
                '<div style="text-align: center;">'
                '<div style="font-size: 20px; font-weight: bold; color: {};">{}/{}</div>'
                '<div style="font-size: 11px; color: #64748b;">{:.1f}%</div>'
                '</div>',
                color, obj.score, obj.assignment.max_score, percentage
            )
        return format_html('<span style="color: #9ca3af;">Not graded</span>')
    score_display.short_description = '🎯 Score'


# ===== EXAM ATTEMPT ADMIN =====

@admin.register(ExamAttempt, site=admin_site)
class ExamAttemptAdmin(admin.ModelAdmin):
    list_display = ['attempt_badge', 'exam', 'student_info', 'status_badge', 'score_display', 'time_taken', 'started_at']
    list_filter = ['status', 'exam__course', 'started_at']
    search_fields = ['enrollment__student__username', 'exam__title']
    list_per_page = 30
    readonly_fields = ['started_at']
    
    fieldsets = (
        ('📋 Attempt Details', {
            'fields': ('enrollment', 'exam', 'attempt_number', 'status')
        }),
        ('⏱️ Timing', {
            'fields': (('started_at', 'submitted_at'), 'time_taken_minutes')
        }),
        ('🎯 Results', {
            'fields': (('score', 'percentage'),)
        }),
    )
    
    def attempt_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #8b5cf6, #7c3aed); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 20px;">📋</div>'
            '<div><strong>Attempt #{}</strong></div>'
            '</div>',
            obj.id
        )
    attempt_badge.short_description = 'Attempt'
    
    def student_info(self, obj):
        return format_html(
            '<div><strong>{}</strong><br><small style="color: #64748b;">{}</small></div>',
            obj.enrollment.student.username,
            obj.enrollment.student.email
        )
    student_info.short_description = 'Student'
    
    def status_badge(self, obj):
        colors = {
            'in_progress': '#f59e0b',
            'submitted': '#3b82f6',
            'graded': '#10b981'
        }
        icons = {
            'in_progress': '⏳',
            'submitted': '📤',
            'graded': '✅'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">'
            '{} {}'
            '</span>',
            colors.get(obj.status, '#9ca3af'),
            icons.get(obj.status, '❓'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def score_display(self, obj):
        if obj.status == 'graded':
            color = '#10b981' if obj.is_passed else '#ef4444'
            
            return format_html(
                '<div style="text-align: center;">'
                '<div style="font-size: 20px; font-weight: bold; color: {};">{}/{}</div>'
                '<div style="font-size: 11px; color: #64748b;">{:.1f}%</div>'
                '</div>',
                color, obj.score, obj.exam.max_score, obj.percentage
            )
        return format_html('<span style="color: #9ca3af;">Pending</span>')
    score_display.short_description = '🎯 Score'
    
    def time_taken(self, obj):
        if obj.time_taken_minutes:
            return format_html(
                '<div style="text-align: center; font-weight: bold; color: #3b82f6;">{} min</div>',
                obj.time_taken_minutes
            )
        return '-'
    time_taken.short_description = '⏱️ Time'


# ===== ANSWER ADMIN =====

@admin.register(Answer, site=admin_site)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['answer_badge', 'question_preview', 'student_info', 'correctness_badge', 'points_earned', 'answered_at']
    list_filter = ['is_correct', 'exam_attempt__exam__course']
    search_fields = ['exam_attempt__enrollment__student__username', 'question__question_text']
    list_per_page = 50
    
    def answer_badge(self, obj):
        icon = '✅' if obj.is_correct else '❌'
        return format_html(
            '<div style="font-size: 24px;">{}</div>',
            icon
        )
    answer_badge.short_description = 'Result'
    
    def question_preview(self, obj):
        preview = obj.question.question_text[:60] + '...' if len(obj.question.question_text) > 60 else obj.question.question_text
        return format_html(
            '<div style="max-width: 300px;"><small>{}</small></div>',
            preview
        )
    question_preview.short_description = 'Question'
    
    def student_info(self, obj):
        return obj.exam_attempt.enrollment.student.username
    student_info.short_description = 'Student'
    
    def correctness_badge(self, obj):
        if obj.is_correct:
            return format_html(
                '<span style="background: #10b981; color: white; padding: 4px 12px; '
                'border-radius: 12px; font-size: 11px; font-weight: bold;">✅ CORRECT</span>'
            )
        return format_html(
            '<span style="background: #ef4444; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold;">❌ INCORRECT</span>'
        )
    correctness_badge.short_description = 'Correctness'
    
    def points_earned(self, obj):
        return format_html(
            '<div style="text-align: center; font-weight: bold; color: {};">{}/{}</div>',
            '#10b981' if obj.is_correct else '#ef4444',
            obj.points_earned,
            obj.question.points
        )
    points_earned.short_description = 'Points'


from django.contrib.auth.models import Group
from django.contrib.auth.admin import GroupAdmin

# Register Group with custom admin site
try:
    admin_site.register(Group, GroupAdmin)
except:
    pass