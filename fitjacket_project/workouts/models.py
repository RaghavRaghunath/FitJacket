from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Exercise(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    muscle_group = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class WorkoutTemplate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    exercises = models.ManyToManyField(Exercise, through='TemplateExercise')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    calories_burned = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.name} (Template)"

class TemplateExercise(models.Model):
    template = models.ForeignKey(WorkoutTemplate, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    sets = models.PositiveIntegerField(default=3)
    reps = models.PositiveIntegerField(default=10)
    rest_seconds = models.PositiveIntegerField(default=60)
    order = models.PositiveIntegerField(default=0)
    calories_burned = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

class CompletedWorkout(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    template = models.ForeignKey(WorkoutTemplate, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    completed_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    calories_burned = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.name} - {self.completed_at.strftime('%Y-%m-%d')}"

class CompletedExercise(models.Model):
    workout = models.ForeignKey(CompletedWorkout, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    sets_completed = models.PositiveIntegerField()
    reps_completed = models.JSONField()  # Stores reps per set, e.g. [10, 10, 8]
    weight_used = models.JSONField(blank=True, null=True)  # Stores weight per set
    notes = models.TextField(blank=True)
    calories_burned = models.PositiveIntegerField(default=0)

User = get_user_model()

class WorkoutSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    workout_type = models.CharField(max_length=100)
    calories_burned = models.PositiveIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)

    @property
    def duration(self):
        return self.end_time - self.start_time

    class Meta:
        ordering = ['-start_time']