from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Profile

class CustomUserCreationForm(UserCreationForm):
    # Add a simple checkbox to let them choose if they are an instructor
    # In a real app, you might want separate signup pages, but this works for now.
    is_instructor = forms.BooleanField(
        required=False, 
        label="I want to teach courses (Instructor Account)"
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email', 'is_instructor')
    


    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_instructor = self.cleaned_data['is_instructor']
        # If not an instructor, they are a student by default
        if not user.is_instructor:
            user.is_student = True
        if commit:
            user.save()
        return user

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Loop through all fields and add Tailwind classes
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all'
            })

# users/forms.py

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'bio', 'location']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply Tailwind styles to all fields
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm'
            })
        # Special styling for the File Input (Avatar)
        self.fields['avatar'].widget.attrs.update({
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md bg-gray-50 text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100'
        })