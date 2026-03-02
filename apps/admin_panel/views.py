from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, ListView, DetailView, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from datetime import timedelta

from apps.accounts.models import User
from apps.properties.models import Property
from apps.inquiries.models import Inquiry
from apps.services.models import FindRoomRequest
from apps.core.choices import PropertyStatus, District, UserType


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin to require admin/staff access."""
    
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


@method_decorator(cache_page(60), name='dispatch')
class DashboardView(AdminRequiredMixin, TemplateView):
    """Simplified & optimized admin dashboard with key metrics only."""
    template_name = 'admin_panel/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        last_7_days = today - timedelta(days=7)
        
        # Aggregate all counts in ONE database call for User stats
        user_stats = User.objects.aggregate(
            total=Count('id'),
            landlords=Count('id', filter=Q(user_type='LANDLORD')),
            tenants=Count('id', filter=Q(user_type='TENANT')),
            new_7d=Count('id', filter=Q(date_joined__date__gte=last_7_days))
        )
        context['total_users'] = user_stats['total']
        context['total_landlords'] = user_stats['landlords']
        context['total_tenants'] = user_stats['tenants']
        context['new_users_7d'] = user_stats['new_7d']
        
        # Aggregate all Property stats in ONE database call
        property_stats = Property.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status='PENDING')),
            approved=Count('id', filter=Q(status='APPROVED'))
        )
        context['total_properties'] = property_stats['total']
        context['pending_properties'] = property_stats['pending']
        context['approved_properties'] = property_stats['approved']
        
        # Aggregate Inquiry stats in ONE database call
        inquiry_stats = Inquiry.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status='PENDING'))
        )
        context['total_inquiries'] = inquiry_stats['total']
        context['pending_inquiries'] = inquiry_stats['pending']
        
        # Service stats - single query
        context['find_room_requests'] = FindRoomRequest.objects.count()
        
        # Recent items - simplified, only 3 items
        context['recent_properties'] = Property.objects.select_related('owner').values(
            'id', 'title', 'status', 'created_at'
        ).order_by('-created_at')[:3]
        
        context['recent_inquiries'] = Inquiry.objects.select_related('rental_property').values(
            'id', 'name', 'status', 'created_at', 'rental_property__title'
        ).order_by('-created_at')[:3]
        
        # Properties by district - top 5 only
        context['properties_by_district'] = Property.objects.values('district').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        return context


class PropertyManagementView(AdminRequiredMixin, ListView):
    """Admin property management list - optimized."""
    model = Property
    template_name = 'admin_panel/properties.html'
    context_object_name = 'properties'
    paginate_by = 25
    
    def get_queryset(self):
        # Only select needed fields to reduce memory
        queryset = Property.objects.select_related('owner').values(
            'id', 'title', 'status', 'price_per_month', 'district', 
            'created_at', 'owner__email'
        ).order_by('-created_at')
        
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        district = self.request.GET.get('district')
        if district:
            queryset = queryset.filter(district=district)
        
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(owner__email__icontains=search)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = PropertyStatus.choices
        context['district_choices'] = District.choices
        context['pending_count'] = Property.objects.filter(status='PENDING').count()
        return context


class PropertyApproveView(AdminRequiredMixin, View):
    """Approve a property."""
    
    def post(self, request, pk):
        property_obj = get_object_or_404(Property, pk=pk)
        property_obj.status = 'APPROVED'
        property_obj.rejection_reason = ''
        property_obj.save()
        messages.success(request, f'Property "{property_obj.title}" has been approved.')
        return redirect('admin_panel:properties')


class PropertyRejectView(AdminRequiredMixin, View):
    """Reject a property."""
    
    def post(self, request, pk):
        property_obj = get_object_or_404(Property, pk=pk)
        reason = request.POST.get('reason', '')
        property_obj.status = 'REJECTED'
        property_obj.rejection_reason = reason
        property_obj.save()
        messages.success(request, f'Property "{property_obj.title}" has been rejected.')
        return redirect('admin_panel:properties')


class PropertyToggleFeaturedView(AdminRequiredMixin, View):
    """Toggle featured status of a property."""
    
    def post(self, request, pk):
        property_obj = get_object_or_404(Property, pk=pk)
        property_obj.is_featured = not property_obj.is_featured
        property_obj.save()
        status = 'featured' if property_obj.is_featured else 'unfeatured'
        messages.success(request, f'Property "{property_obj.title}" is now {status}.')
        return redirect('admin_panel:properties')


class UserManagementView(AdminRequiredMixin, ListView):
    """Admin user management list - optimized."""
    model = User
    template_name = 'admin_panel/users.html'
    context_object_name = 'users'
    paginate_by = 25
    
    def get_queryset(self):
        queryset = User.objects.values(
            'id', 'email', 'first_name', 'last_name', 'user_type', 
            'is_active', 'date_joined'
        ).order_by('-date_joined')
        
        user_type = self.request.GET.get('user_type')
        if user_type:
            queryset = queryset.filter(user_type=user_type)
        
        status = self.request.GET.get('status')
        if status == 'active':
            queryset = queryset.filter(is_active=True)
        elif status == 'inactive':
            queryset = queryset.filter(is_active=False)
        
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(email__icontains=search) | Q(first_name__icontains=search)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_stats = User.objects.aggregate(
            total=Count('id'),
            landlords=Count('id', filter=Q(user_type='LANDLORD')),
            tenants=Count('id', filter=Q(user_type='TENANT')),
            active=Count('id', filter=Q(is_active=True))
        )
        context['user_type_choices'] = UserType.choices
        context['total_users'] = user_stats['total']
        context['total_landlords'] = user_stats['landlords']
        context['total_tenants'] = user_stats['tenants']
        context['active_users'] = user_stats['active']
        return context


class UserToggleActiveView(AdminRequiredMixin, View):
    """Toggle user active status."""
    
    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            messages.error(request, "You cannot deactivate yourself.")
        else:
            user.is_active = not user.is_active
            user.save()
            status = 'activated' if user.is_active else 'deactivated'
            messages.success(request, f'User "{user.email}" has been {status}.')
        return redirect('admin_panel:users')


class InquiryManagementView(AdminRequiredMixin, ListView):
    """Admin inquiry management list - optimized."""
    model = Inquiry
    template_name = 'admin_panel/inquiries.html'
    context_object_name = 'inquiries'
    paginate_by = 25
    
    def get_queryset(self):
        queryset = Inquiry.objects.select_related(
            'rental_property'
        ).values(
            'id', 'name', 'email', 'status', 'created_at', 'rental_property__title'
        ).order_by('-created_at')
        
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(email__icontains=search)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        inquiry_stats = Inquiry.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status='PENDING')),
            responded=Count('id', filter=Q(status='RESPONDED')),
            closed=Count('id', filter=Q(status='CLOSED'))
        )
        context['total_inquiries'] = inquiry_stats['total']
        context['pending_inquiries'] = inquiry_stats['pending']
        context['responded_inquiries'] = inquiry_stats['responded']
        context['closed_inquiries'] = inquiry_stats['closed']
        return context


class ServiceRequestsView(AdminRequiredMixin, ListView):
    """Admin service requests management - simplified."""
    model = FindRoomRequest
    template_name = 'admin_panel/services.html'
    context_object_name = 'find_room_requests'
    paginate_by = 25
    
    def get_queryset(self):
        return FindRoomRequest.objects.select_related('user').values(
            'id', 'budget_range', 'property_type', 'status', 
            'created_at', 'user__email'
        ).order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_count'] = FindRoomRequest.objects.count()
        context['pending_count'] = FindRoomRequest.objects.filter(status='PENDING').count()
        return context



