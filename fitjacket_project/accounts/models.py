from django.db import models

# Create your models here.
# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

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

    friends = models.ManyToManyField("self", symmetrical=True, blank=True)
    
    def __str__(self):
        return self.username
    
class FriendRequest(models.Model):
    from_user = models.ForeignKey(CustomUser, related_name='sent_requests', on_delete=models.CASCADE)
    to_user = models.ForeignKey(CustomUser, related_name='received_requests', on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('from_user', 'to_user')

    def __str__(self):
        return f"{self.from_user} → {self.to_user}"

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('nudge', 'Workout Nudge'),
        ('friend_request', 'Friend Request'),
        ('system', 'System Notification'),
    ]
    
    recipient = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_notifications', null=True, blank=True)
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.notification_type} for {self.recipient.username} from {self.sender.username if self.sender else 'System'}"
