from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Grievance, Category

class StudentRegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'student@college.com'}))
    phone_number = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 98765 43210'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone_number']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Roll No / Student ID'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'STUDENT'
        if commit:
            user.save()
        return user

class GrievanceSubmissionForm(forms.ModelForm):
    class Meta:
        model = Grievance
        fields = ['category', 'title', 'location', 'description', 'student_image']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select', 'required': 'required'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Classroom Fan Not Working in Room 302', 'required': 'required'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Science Block, 2nd Floor, Lab 4', 'required': 'required'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Explain the issue in detail... AI will automatically predict priority and urgency as you type!',
                'id': 'complaintDescription',
                'required': 'required'
            }),
            'student_image': forms.ClearableFileInput(attrs={'class': 'form-control', 'id': 'problemImageInput', 'accept': 'image/*'}),
        }

class AdminGrievanceUpdateForm(forms.ModelForm):
    resolution_date = forms.DateTimeField(
        required=False,
        input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S'],
        widget=forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local', 'class': 'form-control'}),
    )

    class Meta:
        model = Grievance
        fields = [
            'status', 'priority', 'admin_response', 'action_taken',
            'assigned_department', 'assigned_to', 'resolution_proof', 'resolution_date',
        ]
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'admin_response': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'action_taken': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'assigned_department': forms.TextInput(attrs={'class': 'form-control'}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
            'resolution_proof': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['assigned_to'].queryset = User.objects.filter(is_staff=True).order_by('first_name', 'last_name', 'username')
