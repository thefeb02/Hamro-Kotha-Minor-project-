from django import forms
from .models import FindRoomRequest, RoomRequestReply


class FindRoomRequestForm(forms.ModelForm):
    """Form for Find Room service requests - tenant posting a room ad."""
    
    class Meta:
        model = FindRoomRequest
        fields = [
            'title', 'name', 'email', 'phone',
            'property_type', 'district', 'preferred_areas',
            'budget_range', 'bedrooms', 'move_in_date',
            'duration_months', 'additional_requirements'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'placeholder': 'e.g., Looking for 2BHK in Baneshwor Area'
            }),
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'placeholder': 'Your full name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'placeholder': 'your.email@example.com'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'placeholder': '+977-98XXXXXXXX'
            }),
            'property_type': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
            }),
            'district': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
            }),
            'preferred_areas': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'rows': 2,
                'placeholder': 'e.g., Baneshwor, Koteshwor, Tinkune'
            }),
            'budget_range': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
            }),
            'bedrooms': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'min': 1,
                'max': 10
            }),
            'move_in_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
            }),
            'duration_months': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'min': 1,
                'max': 60
            }),
            'additional_requirements': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'rows': 4,
                'placeholder': 'Any specific requirements like parking, pet-friendly, etc.'
            }),
        }
    
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.is_authenticated:
            self.fields['name'].initial = user.get_full_name()
            self.fields['email'].initial = user.email
            self.fields['phone'].initial = getattr(user, 'phone_number', '')


class RoomRequestReplyForm(forms.ModelForm):
    """Form for landlords to reply to room requests."""
    
    class Meta:
        model = RoomRequestReply
        fields = ['message', 'property_link']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
                'rows': 4,
                'placeholder': 'Write your reply... You can describe your property or ask questions.'
            }),
            'property_link': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500',
            }),
        }
    
    def __init__(self, *args, landlord=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['property_link'].required = False
        self.fields['property_link'].empty_label = "-- Select a property (optional) --"
        if landlord:
            from apps.properties.models import Property
            from apps.core.choices import PropertyStatus
            self.fields['property_link'].queryset = Property.objects.filter(
                owner=landlord,
                status=PropertyStatus.APPROVED
            )



