from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum
from .models import Fee, Payment

# Import custom admin site
from courses.admin import admin_site


@admin.register(Fee, site=admin_site)
class FeeAdmin(admin.ModelAdmin):
    list_display = ['fee_badge', 'student', 'course', 'total_fee_display', 'paid_display', 'balance_display', 'status_badge', 'created']
    list_filter = ['created', 'course']
    search_fields = ['student__username', 'course__title']
    list_per_page = 30
    readonly_fields = ['created', 'updated', 'balance']
    
    fieldsets = (
        ('💰 Fee Information', {
            'fields': (('student', 'course'), 'total_fee')
        }),
        ('💵 Payment Details', {
            'fields': (('paid', 'balance'),)
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def fee_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #10b981, #059669); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 20px;">💰</div>'
            '<div><strong>Fee #{}</strong></div>'
            '</div>',
            obj.id
        )
    fee_badge.short_description = 'Fee'
    
    def total_fee_display(self, obj):
        return format_html(
            '<div style="font-size: 16px; font-weight: bold; color: #3b82f6;">KES {:,.2f}</div>',
            obj.total_fee
        )
    total_fee_display.short_description = '💵 Total'
    
    def paid_display(self, obj):
        return format_html(
            '<div style="font-size: 16px; font-weight: bold; color: #10b981;">KES {:,.2f}</div>',
            obj.paid
        )
    paid_display.short_description = '✅ Paid'
    
    def balance_display(self, obj):
        color = '#ef4444' if obj.balance > 0 else '#10b981'
        return format_html(
            '<div style="font-size: 16px; font-weight: bold; color: {};">KES {:,.2f}</div>',
            color, obj.balance
        )
    balance_display.short_description = '⚖️ Balance'
    
    def status_badge(self, obj):
        if obj.balance <= 0:
            return format_html(
                '<span style="background: #10b981; color: white; padding: 4px 12px; '
                'border-radius: 12px; font-size: 11px; font-weight: bold;">✅ PAID</span>'
            )
        elif obj.paid > 0:
            return format_html(
                '<span style="background: #f59e0b; color: white; padding: 4px 12px; '
                'border-radius: 12px; font-size: 11px; font-weight: bold;">⏳ PARTIAL</span>'
            )
        return format_html(
            '<span style="background: #ef4444; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold;">❌ UNPAID</span>'
        )
    status_badge.short_description = 'Status'


@admin.register(Payment, site=admin_site)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_badge', 'fee', 'amount_display', 'method_badge', 'status_badge', 'reference', 'payment_date']
    list_filter = ['payment_method', 'status', 'payment_date']
    search_fields = ['fee__student__username', 'reference', 'transaction_id']
    list_per_page = 30
    readonly_fields = ['created', 'updated']
    date_hierarchy = 'payment_date'
    
    fieldsets = (
        ('💳 Payment Information', {
            'fields': ('fee', 'amount', 'payment_method', 'status')
        }),
        ('📄 Transaction Details', {
            'fields': (('reference', 'transaction_id'), 'payment_date')
        }),
        ('📝 Additional Info', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('🕐 Timestamps', {
            'fields': (('created', 'updated'),),
            'classes': ('collapse',)
        }),
    )
    
    def payment_badge(self, obj):
        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #3b82f6, #2563eb); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 20px;">💳</div>'
            '<div><strong>Payment #{}</strong></div>'
            '</div>',
            obj.id
        )
    payment_badge.short_description = 'Payment'
    
    def amount_display(self, obj):
        return format_html(
            '<div style="font-size: 18px; font-weight: bold; color: #10b981;">KES {:,.2f}</div>',
            obj.amount
        )
    amount_display.short_description = '💰 Amount'
    
    def method_badge(self, obj):
        colors = {
            'mpesa': '#10b981',
            'bank': '#3b82f6',
            'cash': '#f59e0b',
            'card': '#8b5cf6'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">{}</span>',
            colors.get(obj.payment_method, '#64748b'),
            obj.get_payment_method_display()
        )
    method_badge.short_description = 'Method'
    
    def status_badge(self, obj):
        colors = {
            'pending': '#f59e0b',
            'completed': '#10b981',
            'failed': '#ef4444',
            'refunded': '#8b5cf6'
        }
        icons = {
            'pending': '⏳',
            'completed': '✅',
            'failed': '❌',
            'refunded': '🔄'
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">'
            '{} {}'
            '</span>',
            colors.get(obj.status, '#64748b'),
            icons.get(obj.status, '❓'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'