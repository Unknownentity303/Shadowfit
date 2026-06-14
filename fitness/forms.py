from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import UserProfile, Progress


class RegisterForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Full Name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Email Address'})
    )
    username = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Password'})
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Confirm Password'})
    )

    class Meta:
        model = User
        fields = ['full_name', 'email', 'username', 'password', 'confirm_password']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already taken.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already registered.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password')
        p2 = cleaned.get('confirm_password')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Password'})
    )


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['age', 'gender', 'height', 'weight', 'activity_level', 'fitness_goal', 'workout_level']
        widgets = {
            'age': forms.NumberInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Age'}),
            'gender': forms.Select(attrs={'class': 'form-select sf-input'}),
            'height': forms.NumberInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Height (cm)', 'step': '0.1'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Weight (kg)', 'step': '0.1'}),
            'activity_level': forms.Select(attrs={'class': 'form-select sf-input'}),
            'fitness_goal': forms.Select(attrs={'class': 'form-select sf-input'}),
            'workout_level': forms.Select(attrs={'class': 'form-select sf-input'}),
        }


class ProgressForm(forms.ModelForm):
    class Meta:
        model = Progress
        fields = ['weight', 'notes']
        widgets = {
            'weight': forms.NumberInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Current Weight (kg)', 'step': '0.1'}),
            'notes': forms.TextInput(attrs={'class': 'form-control sf-input', 'placeholder': 'Optional notes...'}),
        }


class ProteinLogForm(forms.Form):
    grams = forms.FloatField(
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control sf-input',
            'placeholder': 'Grams of protein',
            'step': '1',
        })
    )
