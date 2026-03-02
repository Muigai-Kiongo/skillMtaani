from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.db.models import Count
from .models import User, Profile

# Import custom admin site
from courses.admin import admin_site


# ===== CUSTOM USER ADMIN =====

@admin.register(User, site=admin_site)
class UserAdmin(BaseUserAdmin):
    list_display = ['user_badge', 'email', 'role_badge', 'status_badge', 'enrollments_count', 'date_joined']
    list_filter = ['is_student', 'is_instructor', 'is_staff', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    list_per_page = 30
    
    fieldsets = (
        ('👤 User Information', {
            'fields': ('username', 'email', 'password')
        }),
        ('📝 Personal Info', {
            'fields': (('first_name', 'last_name'),)
        }),
        ('🎭 Role & Permissions', {
            'fields': (
                ('is_student', 'is_instructor'),
                ('is_active', 'is_staff', 'is_superuser'),
                'groups',
                'user_permissions'
            )
        }),
        ('📅 Important Dates', {
            'fields': (('date_joined', 'last_login'),)
        }),
    )
    
    add_fieldsets = (
        ('Create New User', {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'is_student', 'is_instructor'),
        }),
    )
    
    def user_badge(self, obj):
        initial = obj.username[0].upper()
        color = '#3b82f6' if obj.is_instructor else '#10b981' if obj.is_student else '#64748b'
        
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: {}; '
            'border-radius: 50%; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 16px; font-weight: bold;">{}</div>'
            '<div><strong>{}</strong></div>'
            '</div>',
            color, initial, obj.username
        )
    user_badge.short_description = 'User'
    
    def role_badge(self, obj):
        if obj.is_superuser:
            return mark_safe(
                '<span style="background: #ef4444; color: white; padding: 4px 12px; '
                'border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">👑 ADMIN</span>'
            )
        elif obj.is_instructor:
            return mark_safe(
                '<span style="background: #3b82f6; color: white; padding: 4px 12px; '
                'border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">👨‍🏫 INSTRUCTOR</span>'
            )
        elif obj.is_student:
            return mark_safe(
                '<span style="background: #10b981; color: white; padding: 4px 12px; '
                'border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">👨‍🎓 STUDENT</span>'
            )
        return mark_safe(
            '<span style="background: #64748b; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">👤 USER</span>'
        )
    role_badge.short_description = 'Role'
    
    def status_badge(self, obj):
        if obj.is_active:
            return mark_safe('<span style="color: #10b981; font-weight: bold;">🟢 Active</span>')
        return mark_safe('<span style="color: #ef4444; font-weight: bold;">🔴 Inactive</span>')
    status_badge.short_description = 'Status'
    
    def enrollments_count(self, obj):
        from courses.models import Enrollment, Course
        if obj.is_student:
            count = Enrollment.objects.filter(student=obj).count()
            return format_html(
                '<div style="text-align: center; font-weight: bold; color: #3b82f6;">{}</div>',
                count
            )
        elif obj.is_instructor:
            count = Course.objects.filter(owner=obj).count()
            return format_html(
                '<div style="text-align: center; font-weight: bold; color: #10b981;">{} courses</div>',
                count
            )
        return '-'
    enrollments_count.short_description = 'Courses/Enrollments'
    
    actions = ['activate_users', 'deactivate_users', 'make_instructor', 'make_student']
    
    def activate_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'✅ {updated} users activated.')
    activate_users.short_description = '✅ Activate selected users'
    
    def deactivate_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'🔴 {updated} users deactivated.')
    deactivate_users.short_description = '🔴 Deactivate selected users'
    
    def make_instructor(self, request, queryset):
        updated = queryset.update(is_instructor=True, is_student=False)
        self.message_user(request, f'👨‍🏫 {updated} users set as instructors.')
    make_instructor.short_description = '👨‍🏫 Set as Instructor'
    
    def make_student(self, request, queryset):
        updated = queryset.update(is_student=True, is_instructor=False)
        self.message_user(request, f'👨‍🎓 {updated} users set as students.')
    make_student.short_description = '👨‍🎓 Set as Student'


# ===== PROFILE ADMIN =====

@admin.register(Profile, site=admin_site)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['profile_badge', 'user', 'user_role', 'location', 'created']
    list_filter = ['user__is_student', 'user__is_instructor', 'created']
    search_fields = ['user__username', 'user__email', 'bio', 'location']
    readonly_fields = ['created', 'updated']
    
    fieldsets = (
        ('👤 Profile Information', {
            'fields': ('user', 'avatar', 'bio')
        }),
        ('📍 Contact Details', {
            'fields': (('location', 'phone_number'),)
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def profile_badge(self, obj):
        initial = obj.user.username[0].upper()
        
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover;" />',
                obj.avatar.url
            )
        
        return format_html(
            '<div style="width: 40px; height: 40px; background: #3b82f6; '
            'border-radius: 50%; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 16px; font-weight: bold;">{}</div>',
            initial
        )
    profile_badge.short_description = 'Avatar'
    
    def user_role(self, obj):
        if obj.user.is_instructor:
            return mark_safe('<span style="color: #3b82f6; font-weight: bold;">👨‍🏫 Instructor</span>')
        elif obj.user.is_student:
            return mark_safe('<span style="color: #10b981; font-weight: bold;">👨‍🎓 Student</span>')
        return mark_safe('<span style="color: #64748b;">User</span>')
    user_role.short_description = 'Role'