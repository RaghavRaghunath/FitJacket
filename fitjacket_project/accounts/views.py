# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, update_session_auth_hash
from django.contrib import messages
from .forms import CustomUserCreationForm, CustomUser, forms, EditProfileForm
from workouts.models import WorkoutTemplate, Exercise, CompletedWorkout, TemplateExercise
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import requests
from django.utils.timezone import now, timedelta
from django.db.models import Sum
from django.contrib.auth import get_user_model
from .models import FriendRequest
from django.shortcuts import get_object_or_404



User = get_user_model()

def home_view(request):
    recent_workouts = None
    if request.user.is_authenticated:
        recent_workouts = CompletedWorkout.objects.filter(user=request.user).order_by('-completed_at')[:3]
    return render(request, 'home.html', {
        'recent_workouts': recent_workouts
    })

@login_required
def edit_profile(request):
    user = request.user
    if request.method == 'POST':
        form = EditProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
       form = EditProfileForm(request.POST or None, instance=request.user)


    return render(request, 'edit_profile.html', {
        'form': form
    })

api_key = ""

@csrf_exempt
def chat_with_llm(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_message = data.get("message")

        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": "meta-llama/llama-4-scout-17b-16e-instruct", 
            "messages": [
                {"role": "system", "content": "You are a helpful and motivating fitness assistant."},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.7
        }

        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            result = response.json()
            reply = result["choices"][0]["message"]["content"]
            return JsonResponse({"reply": reply})
        else:
            return JsonResponse({"reply": "Something went wrong with the AI response."}, status=500)
def chatbot(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_message = data.get('message', '').lower()
        
        # Check if this is the first message (welcome message not sent yet)
        first_message = data.get('first_message', False)
        
        if first_message:
            # Send welcome message for first interaction
            return JsonResponse({
                'response': [
                    "👋 Welcome to FitJacket!",
                    "I'm your virtual fitting assistant.",
                    "How can I help you with your fitness goals today?"
                ],
                'first_message': False  # Mark that welcome has been shown
            })

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'registration/login.html')
 # Your existing chatbot logic
    if any(word in user_message for word in ['hello', 'hi', 'hey']):
            response = "Hello! How can I assist you today?"
    elif 'workout' in user_message:
            response = "I can help with workout recommendations..."
    else:
            response = "I'm here to help with your fitness questions. What would you like to know?"
        
    return JsonResponse({'response': [response]})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def dashboard_view(request):
    recent_workouts = CompletedWorkout.objects.filter(user=request.user).order_by('-completed_at')[:3]
    all_users = CustomUser.objects.exclude(id=request.user.id)
    incoming_requests = FriendRequest.objects.filter(to_user=request.user)


    calories_burned = calculate_calories_burned(request)
    total_workouts = calculate_total_workouts(request)
    workouts_this_week = calculate_workouts_week(request)
    
    return render(request, 'dashboard.html', {
        'user': request.user,
        'recent_workouts': recent_workouts,
        'calories_burned': calories_burned,
        'total_workouts': total_workouts,
        'workouts_this_week': workouts_this_week,
        'all_users': all_users,
        'incoming_requests': incoming_requests,
    })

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

def forgot_password(request):
    if request.method == 'POST':
        form = SecurityQuestionForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            try:
                user = CustomUser.objects.get(username=username)
                request.session['reset_username'] = user.username
                return redirect('security_question')
            except CustomUser.DoesNotExist:
                messages.error(request, "User with this username does not exist.")
    else:
        form = SecurityQuestionForm()
    
    return render(request, 'registration/forgot_password.html', {'form': form})

def security_question(request):
    if 'reset_username' not in request.session:
        return redirect('forgot_password_view')
    
    try:
        user = CustomUser.objects.get(username=request.session['reset_username'])
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('forgot_password_view')

    if request.method == 'POST':
        form = AnswerSecurityQuestionForm(request.POST, user=user)
        if form.is_valid():
            request.session['verified_user'] = user.username
            return redirect('reset_password')
    else:
        form = AnswerSecurityQuestionForm(user=user)
    
    return render(request, 'registration/security_question.html', {
        'form': form,
        'question': user.get_security_question_display()
    })

def reset_password(request):
    if 'verified_user' not in request.session:
        return redirect('forgot_password_view')
    
    try:
        user = CustomUser.objects.get(username=request.session['verified_user'])
    except CustomUser.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('forgot_password_view')

    if request.method == 'POST':
        form = NewPasswordForm(request.POST)
        if form.is_valid():
            user.set_password(form.cleaned_data['new_password1'])
            user.save()
            update_session_auth_hash(request, user)
            del request.session['verified_user']
            if 'reset_username' in request.session:
                del request.session['reset_username']
            messages.success(request, 'Your password has been reset successfully!')
            return redirect('login')
    else:
        form = NewPasswordForm()
    
    return render(request, 'registration/reset_password.html', {'form': form})

def calculate_total_workouts(request):
    return CompletedWorkout.objects.filter(
        user=request.user,
    ).count()

def calculate_calories_burned(request):
    return CompletedWorkout.objects.filter(user=request.user).aggregate(
        total=Sum('calories_burned')
    )['total'] or 0

def calculate_workouts_week(request):

    today = now().date()
    week_start = today - timedelta(days=today.weekday())
    return CompletedWorkout.objects.filter(
        user=request.user,
        completed_at__date__gte=week_start
    ).count()

@login_required
def add_friend(request, user_id):
    try:
        friend = User.objects.get(id=user_id)
        if friend != request.user:
            request.user.friends.add(friend)
            friend.friends.add(request.user)  # symmetrical
        return redirect('dashboard')  # or redirect wherever you want
    except User.DoesNotExist:
        return redirect('dashboard')

@login_required
def friends_list(request):
    return render(request, 'friends_list.html', {
        'friends': request.user.friends.all()
    })

@login_required
def send_friend_request(request, user_id):
    try:
        to_user = CustomUser.objects.get(id=user_id)
        if to_user != request.user:
            FriendRequest.objects.get_or_create(from_user=request.user, to_user=to_user)
        return redirect('social')
    except CustomUser.DoesNotExist:
        return redirect('social')

@login_required
def accept_friend_request(request, request_id):
    try:
        f_request = FriendRequest.objects.get(id=request_id, to_user=request.user)
        from_user = f_request.from_user
        request.user.friends.add(from_user)
        from_user.friends.add(request.user)
        f_request.delete()
        return redirect('dashboard')
    except FriendRequest.DoesNotExist:
        return redirect('dashboard')

@login_required
def delete_friend_request(request, request_id):
    try:
        f_request = FriendRequest.objects.get(id=request_id, to_user=request.user)
        f_request.delete()
        return redirect('dashboard')
    except FriendRequest.DoesNotExist:
        return redirect('dashboard')
    
def social_view(request):
    all_users = CustomUser.objects.exclude(id=request.user.id)
    incoming_requests = FriendRequest.objects.filter(to_user=request.user)
    outgoing_requests = FriendRequest.objects.filter(from_user=request.user)
    pending_map = {req.to_user_id: req.id for req in outgoing_requests}

    #Grab friend info
    friends = request.user.friends.all()
    friend_stats = []
    for friend in friends:
        total_workouts = CompletedWorkout.objects.filter(user=friend).count()
        total_calories = CompletedWorkout.objects.filter(user=friend).aggregate(Sum('calories_burned'))['calories_burned__sum'] or 0

        friend_stats.append({
            'friend': friend,
            'goal': friend.get_fitness_goal_display(),
            'workouts': total_workouts,
            'calories': total_calories
        })

    return render(request, 'social.html', {
        'all_users': all_users,
        'incoming_requests': incoming_requests,
        'outgoing_requests': outgoing_requests,
        'pending_map': pending_map, 
        'friend_stats': friend_stats,
        'user': request.user,
    })

@login_required
def unfriend_user(request, user_id):
    try:
        friend = CustomUser.objects.get(id=user_id)
        request.user.friends.remove(friend)
        friend.friends.remove(request.user)
        return redirect('social')
    except CustomUser.DoesNotExist:
        return redirect('social')
    

@login_required
def cancel_friend_request(request, request_id):
    f_request = get_object_or_404(FriendRequest, id=request_id, from_user=request.user)
    print("🗑️ Deleting friend request:", f_request)
    f_request.delete()
    return redirect('social')