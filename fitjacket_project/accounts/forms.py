# accounts/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    security_question = forms.ChoiceField(
        choices=CustomUser.SECURITY_QUESTIONS,
        required=True
    )
    security_answer = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={'autocomplete': 'off'})
    )
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password1', 'password2', 
                 'security_question', 'security_answer')
        
class SecurityQuestionForm(forms.Form):
    username = forms.CharField(max_length=150, required=True)
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError("User with this username does not exist.")
        return username

class AnswerSecurityQuestionForm(forms.Form):
    security_answer = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={'autocomplete': 'off'})
    )
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
    
    def clean_security_answer(self):
        answer = self.cleaned_data.get('security_answer')
        if not self.user.security_answer.lower() == answer.lower():
            raise forms.ValidationError("Incorrect answer to security question.")
        return answer

class NewPasswordForm(forms.Form):
    new_password1 = forms.CharField(
        widget=forms.PasswordInput,
        required=True
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput,
        required=True
    )
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('new_password1')
        password2 = cleaned_data.get('new_password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match.")
        
        return cleaned_data