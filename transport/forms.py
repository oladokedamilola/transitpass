# transport/forms.py
from django import forms
from .models import *
from django.utils import timezone
from datetime import timedelta
from transport.models import TransportPass

PASS_PRICES = {
    'daily': 500,
    'weekly': 2000,
    'monthly': 7000,
}

class TransportPassForm(forms.ModelForm):
    class Meta:
        model = TransportPass
        fields = ['pass_type']

    def __init__(self, *args, **kwargs):
        self.passenger_profile = kwargs.pop('passenger_profile', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        pass_type = cleaned_data.get('pass_type')

        if pass_type and self.passenger_profile:
            cost = PASS_PRICES[pass_type]
            if self.passenger_profile.wallet_balance < cost:
                raise forms.ValidationError(f"Insufficient balance for a {pass_type} pass (₦{cost})")
        return cleaned_data

    def save(self, commit=True, user=None):
        instance = super().save(commit=False)
        instance.user = user
        now = timezone.now()

        # Set validity period
        if instance.pass_type == 'daily':
            instance.valid_to = now + timedelta(days=1)
        elif instance.pass_type == 'weekly':
            instance.valid_to = now + timedelta(weeks=1)
        elif instance.pass_type == 'monthly':
            instance.valid_to = now + timedelta(days=30)

        instance.is_paid = True

        if commit:
            instance.save()
            instance.generate_qr_code()
            instance.save(update_fields=['qr_code'])

            # Deduct wallet balance
            cost = PASS_PRICES[instance.pass_type]
            self.passenger_profile.wallet_balance -= cost
            self.passenger_profile.save(update_fields=['wallet_balance'])

        return instance



REPORT_REASONS = [
    ('harassment', 'Harassment'),
    ('extortion', 'Extortion'),
    ('physical_assault', 'Physical Assault'),
    ('verbal_abuse', 'Verbal Abuse'),
    ('other', 'Other (please specify)'),
]

class AgberoReportForm(forms.ModelForm):
    reason = forms.ChoiceField(choices=REPORT_REASONS, label="Reason")
    other_description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3, 'maxlength': '200'}),
        label="Describe the incident (max 200 characters)"
    )
    location = forms.CharField(max_length=255, label="Incident Location (e.g., Oshodi, Lagos)")

    class Meta:
        model = AgberoReport
        fields = ['reason', 'other_description', 'location']

    def clean(self):
        cleaned_data = super().clean()
        reason = cleaned_data.get('reason')
        other_description = cleaned_data.get('other_description')

        if reason == 'other' and not other_description:
            self.add_error('other_description', 'Please describe the incident.')

        return cleaned_data
    


from .models import TravelUpdate

class TravelUpdateForm(forms.ModelForm):
    class Meta:
        model = TravelUpdate
        fields = ['title', 'description', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter update title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Describe the update'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }