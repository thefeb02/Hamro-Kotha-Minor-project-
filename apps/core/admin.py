"""
Core app admin configuration.
"""

from django.contrib import admin
from .models import Report, SiteConfiguration, ContactMessage


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['id', 'content_type', 'reason', 'status', 'reported_by', 'created_at']
    list_filter = ['content_type', 'reason', 'status', 'created_at']
    search_fields = ['description', 'reported_by__email']
    readonly_fields = ['created_at', 'resolved_at']
    raw_id_fields = ['reported_by', 'reviewed_by']
    
    fieldsets = (
        ('Report Details', {
            'fields': ('content_type', 'object_id', 'reason', 'description')
        }),
        ('Status', {
            'fields': ('status', 'admin_notes', 'reviewed_by')
        }),
        ('Reporter', {
            'fields': ('reported_by',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'resolved_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['id', 'created_at', 'read_at', 'responded_at']
    
    fieldsets = (
        ('Message Details', {
            'fields': ('name', 'email', 'phone', 'subject', 'message')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('id', 'created_at', 'read_at', 'responded_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_delete_permission(self, request, obj=None):
        # Prevent accidental deletion of contact messages
        return request.user.is_superuser


@admin.register(SiteConfiguration)
class SiteConfigurationAdmin(admin.ModelAdmin):
    list_display = ['site_name', 'contact_email', 'registration_open']
    
    def has_add_permission(self, request):
        # Only allow one instance
        return not SiteConfiguration.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        return False
