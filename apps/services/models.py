import uuid
from django.db import models
from django.conf import settings
from django.urls import reverse
# Note: ShiftHomeRequest model has been removed


class FindRoomRequest(models.Model):
    """Request from a tenant looking for a room/property - visible to landlords."""
    
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('MATCHED', 'Matched'),
        ('CLOSED', 'Closed'),
    ]
    
    BUDGET_CHOICES = [
        ('5000-10000', 'Rs. 5,000 - 10,000'),
        ('10000-15000', 'Rs. 10,000 - 15,000'),
        ('15000-20000', 'Rs. 15,000 - 20,000'),
        ('20000-30000', 'Rs. 20,000 - 30,000'),
        ('30000-50000', 'Rs. 30,000 - 50,000'),
        ('50000+', 'Rs. 50,000+'),
    ]
    
    PROPERTY_TYPES = [
        ('ROOM', 'Single Room'),
        ('FLAT', 'Flat/Apartment'),
        ('HOUSE', 'Full House'),
        ('ANY', 'Any Type'),
    ]
    
    DISTRICT_CHOICES = [
        ('RUPANDEHI', 'Butwal (Rupandehi)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='find_room_requests'
    )
    
    # Title for the ad
    title = models.CharField(max_length=200, help_text="Short title for your room request")
    
    # Contact
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    
    # Requirements
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPES)
    district = models.CharField(max_length=20, choices=DISTRICT_CHOICES)
    preferred_areas = models.TextField(help_text="Comma-separated list of preferred areas")
    budget_range = models.CharField(max_length=20, choices=BUDGET_CHOICES)
    bedrooms = models.PositiveIntegerField(default=1)
    
    # Preferences
    move_in_date = models.DateField()
    duration_months = models.PositiveIntegerField(default=12, help_text="Expected stay duration in months")
    additional_requirements = models.TextField(blank=True, help_text="Any specific requirements")
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    
    # View count
    views_count = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Room Request'
        verbose_name_plural = 'Room Requests'
    
    def __str__(self):
        return f"{self.title} - {self.get_district_display()}"
    
    def get_absolute_url(self):
        return reverse('services:room_request_detail', kwargs={'pk': self.pk})
    
    @property
    def replies_count(self):
        return self.replies.count()


class RoomRequestReply(models.Model):
    """Reply/comment on a room request by landlords."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room_request = models.ForeignKey(
        FindRoomRequest,
        on_delete=models.CASCADE,
        related_name='replies'
    )
    landlord = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='room_request_replies'
    )
    message = models.TextField()
    property_link = models.ForeignKey(
        'properties.Property',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='room_request_replies',
        help_text="Optionally link one of your properties"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Room Request Reply'
        verbose_name_plural = 'Room Request Replies'
    
    def __str__(self):
        return f"Reply by {self.landlord.get_full_name()} on {self.room_request.title}"



