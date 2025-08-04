# accounts/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, PassengerProfile, DriverProfile

class PassengerRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'passenger'
        if commit:
            user.save()
            PassengerProfile.objects.create(
                user=user
            )
        return user


class DriverRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'driver'
        if commit:
            user.save()
            DriverProfile.objects.create(
                user=user
            )
        return user

from django.contrib.auth.forms import AuthenticationForm

class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )



class IdentityVerificationForm(forms.Form):
    id_type = forms.ChoiceField(choices=[('nin', 'NIN'), ('bvn', 'BVN')], widget=forms.Select(attrs={'class': 'form-control'}))
    id_number = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter NIN or BVN'}))

class LicenseVerificationForm(forms.Form):
    license_number = forms.CharField(max_length=20, label="Enter Your License Number")

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'profile_image']

class PassengerProfileForm(forms.ModelForm):
    class Meta:
        model = PassengerProfile
        fields = ['phone', 'address']

class DriverProfileForm(forms.ModelForm):
    class Meta:
        model = DriverProfile
        fields = ['phone', 'address']