from django.db import models

# Create your models here.
# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    SECURITY_QUESTIONS = [
        ('pet', "What was your first pet's name?"),
        ('mother', "What is your mother's maiden name?"),
        ('city', "What city were you born in?"),
        ('school', "What was the name of your first school?"),
    ]

    GOAL_CHOICES = [
        ('lose_weight', "Lose Weight"),
        ('build_muscle', "Build Muscle"),
        ('increase_endurance', "Increase Endurance"),
        ('stay_active', "Stay Active"),
    ]

    fitness_goal = models.CharField(
        max_length=50,
        choices=GOAL_CHOICES,
        blank=True,
        help_text="Select your primary fitness goal",
        default='lose_weight'
    )
    
    security_question = models.CharField(
        max_length=50,
        choices=SECURITY_QUESTIONS,
        blank=False,
        help_text="Select a security question",
        default="pet"
    )
    security_answer = models.CharField(
        max_length=200,
        blank=False,
        help_text="Answer to your security question",
        default='temp_answer'
    )
    
    def __str__(self):
        return self.username