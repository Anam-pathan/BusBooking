from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import BusPass, Complaint, StudentPass, Ticket


class SignupForm(UserCreationForm):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['name', 'email', 'username', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'autofocus': True}))


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['passenger_name', 'bus', 'from_stop', 'to_stop']


class BusPassForm(forms.ModelForm):
    class Meta:
        model = BusPass
        fields = ['passenger_name', 'bus', 'duration']


class StudentPassForm(forms.ModelForm):
    class Meta:
        model = StudentPass
        fields = ['student_name', 'student_id', 'institution', 'bus']


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['complaint_type', 'bus_number', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }
