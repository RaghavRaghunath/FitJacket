from django import forms
from django.contrib.auth.models import User

class SecurityQuestionForm(forms.Form):
    username = forms.CharField(max_length=150, required=True)
    security_answer = forms.CharField(max_length=255, required=True)

class PasswordResetForm(forms.Form):
    new_password = forms.CharField(widget=forms.PasswordInput, required=True)
    confirm_password = forms.CharField(widget=forms.PasswordInput, required=True)
    security_question = forms.CharField(max_length=255, required=True)      

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")
        security_question = cleaned_data.get("security_question")
        if new_password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        if not security_question:
            raise forms.ValidationError("Security question cannot be empty.")
        return cleaned_data
    def save(self, user):
        user.set_password(self.cleaned_data["new_password"])                
        user.save()
        return user
    
