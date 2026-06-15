from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import CitizenReport, UserProfile


class AdminRegistrationForm(UserCreationForm):
    phone_number = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. +1234567890', 'class': 'form-control'}),
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'

    def clean_phone_number(self):
        phone = self.cleaned_data['phone_number'].strip()
        if UserProfile.objects.filter(phone_number=phone).exists():
            raise forms.ValidationError('This phone number is already registered.')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data.get('email', '')
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                role=UserProfile.ROLE_ADMIN,
                phone_number=self.cleaned_data['phone_number'],
            )
        return user


class DriverRegistrationForm(UserCreationForm):
    phone_number = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. +1234567890', 'class': 'form-control'}),
    )

    class Meta:
        model = User
        fields = ('username', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'

    def clean_phone_number(self):
        phone = self.cleaned_data['phone_number'].strip()
        if UserProfile.objects.filter(phone_number=phone).exists():
            raise forms.ValidationError('This phone number is already registered.')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                role=UserProfile.ROLE_DRIVER,
                phone_number=self.cleaned_data['phone_number'],
            )
        return user


class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}),
    )


class CitizenPhoneForm(forms.Form):
    phone_number = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your phone number',
        }),
    )


class CitizenReportForm(forms.ModelForm):
    class Meta:
        model = CitizenReport
        fields = ('address', 'description')
        widgets = {
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter the address where garbage was not collected',
                'id': 'report-address',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the issue (e.g. garbage not collected for 3 days)',
            }),
        }


class AssignDriverForm(forms.Form):
    driver_phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Driver phone number',
        }),
    )


class StatusUpdateForm(forms.Form):
    status = forms.ChoiceField(
        choices=CitizenReport.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
