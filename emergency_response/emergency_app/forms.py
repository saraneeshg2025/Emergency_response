from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import DisasterIncident, Alert, Resource, IncidentUpdate, Responder


class RegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50)
    last_name  = forms.CharField(max_length=50)
    role       = forms.ChoiceField(choices=Responder.ROLES)
    phone      = forms.CharField(max_length=20, required=False)
    department = forms.CharField(max_length=100, required=False)

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email      = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name  = self.cleaned_data['last_name']
        if commit:
            user.save()
            Responder.objects.create(
                user       = user,
                role       = self.cleaned_data['role'],
                phone      = self.cleaned_data.get('phone', ''),
                department = self.cleaned_data.get('department', ''),
            )
        return user


class IncidentForm(forms.ModelForm):
    class Meta:
        model  = DisasterIncident
        fields = ['title', 'disaster_type', 'severity', 'description',
                  'location', 'latitude', 'longitude', 'affected_people']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'latitude':    forms.NumberInput(attrs={'step': 'any', 'placeholder': 'e.g. 11.0168'}),
            'longitude':   forms.NumberInput(attrs={'step': 'any', 'placeholder': 'e.g. 76.9558'}),
        }


class AlertForm(forms.ModelForm):
    class Meta:
        model  = Alert
        fields = ['alert_type', 'message', 'target_area']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
        }


class ResourceForm(forms.ModelForm):
    class Meta:
        model  = Resource
        fields = ['name', 'resource_type', 'status', 'quantity', 'location', 'contact']


class IncidentUpdateForm(forms.ModelForm):
    class Meta:
        model  = IncidentUpdate
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Post a situation update…'}),
        }


class IncidentStatusForm(forms.ModelForm):
    class Meta:
        model  = DisasterIncident
        fields = ['status', 'severity', 'assigned_to']
