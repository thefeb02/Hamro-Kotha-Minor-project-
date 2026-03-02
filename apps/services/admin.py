from django.contrib import admin
from django.utils.html import format_html
from .models import FindRoomRequest


@admin.register(FindRoomRequest)
class FindRoomRequestAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'name', 'phone', 'district', 'property_type',
        'budget_range', 'status_badge', 'move_in_date', 'created_at'
    ]
    list_filter = ['status', 'district', 'property_type', 'budget_range', 'created_at']
    search_fields = ['name', 'email', 'phone', 'preferred_areas']
    readonly_fields = [
        'id', 'user', 'name', 'email', 'phone',
        'property_type', 'district', 'preferred_areas',
        'budget_range', 'bedrooms', 'move_in_date',
        'duration_months', 'additional_requirements',
        'created_at', 'updated_at'
    ]
    list_per_page = 25
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Request Information', {
            'fields': ('id', 'user', 'status')
        }),
        ('Contact Details', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Requirements', {
            'fields': ('property_type', 'district', 'preferred_areas', 'budget_range', 'bedrooms')
        }),
        ('Schedule', {
            'fields': ('move_in_date', 'duration_months')
        }),
        ('Additional Information', {
            'fields': ('additional_requirements', 'admin_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        colors = {
            'PENDING': '#f59e0b',
            'REVIEWING': '#3b82f6',
            'MATCHED': '#10b981',
            'CLOSED': '#6b7280',
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 10px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    actions = ['mark_reviewing', 'mark_matched', 'mark_closed']
    
    @admin.action(description='Mark selected as Under Review')
    def mark_reviewing(self, request, queryset):
        updated = queryset.update(status='REVIEWING')
        self.message_user(request, f'{updated} requests marked as under review.')
    
    @admin.action(description='Mark selected as Matched')
    def mark_matched(self, request, queryset):
        updated = queryset.update(status='MATCHED')
        self.message_user(request, f'{updated} requests marked as matched.')
    
    @admin.action(description='Mark selected as Closed')
    def mark_closed(self, request, queryset):
        updated = queryset.update(status='CLOSED')
        self.message_user(request, f'{updated} requests marked as closed.')
