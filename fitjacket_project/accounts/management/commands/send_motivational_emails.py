from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
import random

User = get_user_model()

MOTIVATIONAL_QUOTES = [
    "Push yourself, because no one else is going to do it for you.",
    "Every workout counts!",
    "Strive for progress, not perfection.",
    "Stay dedicated. Results are coming.",
    "One workout at a time, one step closer to your goal.",
]

class Command(BaseCommand):
    help = 'Sends daily motivational emails to all users'

    def handle(self, *args, **kwargs):
        users = User.objects.filter(is_active=True)
        for user in users:
            if user.email:
                quote = random.choice(MOTIVATIONAL_QUOTES)
                send_mail(
                    subject='💪 Daily Motivation from FitJacket',
                    message=f"Hey {user.username},\n\n{quote}\n\n– FitJacket Team",
                    from_email='noreply@fitjacket.com',
                    recipient_list=[user.email],
                    fail_silently=False,
                )
        self.stdout.write(self.style.SUCCESS('Motivational emails sent.'))
