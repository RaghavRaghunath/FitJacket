from django import forms
from .models import WorkoutTemplate, Exercise, TemplateExercise

class WorkoutTemplateForm(forms.ModelForm):
    class Meta:
        model = WorkoutTemplate
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class ExerciseForm(forms.ModelForm):
    class Meta:
        model = Exercise
        fields = ['name', 'description', 'muscle_group']


class TemplateExerciseForm(forms.ModelForm):
    exercise_name = forms.CharField(
        label="Exercise Name",
        widget=forms.TextInput(attrs={
            "list": "exercise-options",
            "autocomplete": "off",  # turn off browser’s own autocomplete
        }),
    )

    class Meta:
        model = TemplateExercise
        fields = ['exercise_name', 'sets', 'reps', 'rest_seconds', 'order', 'calories_burned']
        widgets = {
            'sets': forms.NumberInput(attrs={'min': 1}),
            'reps': forms.NumberInput(attrs={'min': 1}),
            'rest_seconds': forms.NumberInput(attrs={'min': 0}),
            'order': forms.NumberInput(attrs={'min': 0}),
            'calories_burned': forms.NumberInput(attrs={'min': 0}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['exercise'].queryset = Exercise.objects.all()

class LogWorkoutForm(forms.Form):
    template = forms.ModelChoiceField(
        queryset=WorkoutTemplate.objects.none(),
        label="Select Workout",
        empty_label="-- Select a saved workout --"
    )
    
    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['template'].queryset = WorkoutTemplate.objects.filter(user=user)