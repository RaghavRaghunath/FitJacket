from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import WorkoutTemplate, Exercise, CompletedWorkout, TemplateExercise, CompletedExercise
from .forms import WorkoutTemplateForm, ExerciseForm, TemplateExerciseForm, LogWorkoutForm
import requests
from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from .models import WorkoutSession
import logging

def workout_time_stats(request):
    # Get time ranges
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    
    # Calculate durations
    daily_sessions = WorkoutSession.objects.filter(
        user=request.user,
        start_time__date=today
    )
    daily_duration = sum(
        (s.duration for s in daily_sessions),
        timedelta()
    )
    
    weekly_sessions = WorkoutSession.objects.filter(
        user=request.user,
        start_time__date__gte=week_start
    )
    weekly_duration = sum(
        (s.duration for s in weekly_sessions),
        timedelta()
    )
    
    monthly_sessions = WorkoutSession.objects.filter(
        user=request.user,
        start_time__date__gte=month_start
    )
    monthly_duration = sum(
        (s.duration for s in monthly_sessions),
        timedelta()
    )
    
    return {
        'daily': daily_duration,
        'weekly': weekly_duration,
        'monthly': monthly_duration,
        'total_sessions': WorkoutSession.objects.filter(user=request.user).count()
    }

@login_required
def workout_dashboard(request):
    if request.method == 'POST':
        delete_id = request.POST.get('delete_template')
        if delete_id:
            print("POST received to delete template ID:", delete_id)
            try:
                template = WorkoutTemplate.objects.get(id=delete_id, user=request.user)
                template.delete()
            except WorkoutTemplate.DoesNotExist:
                pass  # optionally handle the error
                

        if request.POST.get('clear_workouts'):
            id = request.POST.get('clear_workouts')
            try:
                workout = CompletedWorkout.objects.get(id=id, user=request.user)
                workout.delete()
            except CompletedWorkout.DoesNotExist:
                pass

    templates = WorkoutTemplate.objects.filter(user=request.user)
    recent_workouts = CompletedWorkout.objects.filter(user=request.user).order_by('-completed_at')[:3]

    return render(request, 'workouts/dashboard.html', {
        'templates': templates,
        'recent_workouts': recent_workouts
    })


@login_required
def create_template(request):
    if request.method == 'POST':
        form = WorkoutTemplateForm(request.POST)
        if form.is_valid():
            template = form.save(commit=False)
            template.user = request.user
            template.save()
        return redirect('workouts:workout_dashboard')
    else:
        form = WorkoutTemplateForm()
    
    return render(request, 'workouts/create_template.html', {'form': form})

@login_required
def edit_template(request, template_id):
    template = get_object_or_404(WorkoutTemplate, id=template_id, user=request.user)

    if request.method == 'POST':
        # Handle DELETE
        if 'delete_exercise' in request.POST:
            TemplateExercise.objects.filter(id=request.POST['delete_exercise'], template=template).delete()
            return redirect('workouts:edit_template', template_id=template.id)

        # Handle ADD
        form = TemplateExerciseForm(request.POST)
        if form.is_valid():
            exercise_name = form.cleaned_data['exercise_name']
            exercise, _ = Exercise.objects.get_or_create(name=exercise_name)

            TemplateExercise.objects.create(
                template=template,
                exercise=exercise,
                sets=form.cleaned_data['sets'],
                reps=form.cleaned_data['reps'],
                rest_seconds=form.cleaned_data['rest_seconds'],
                order=form.cleaned_data['order'],
                calories_burned=form.cleaned_data['calories_burned']
            )
            return redirect('workouts:edit_template', template_id=template.id)
    else:
        form = TemplateExerciseForm()

    exercises = TemplateExercise.objects.filter(template=template).select_related('exercise')

    return render(request, 'workouts/edit_template.html', {
        'template': template,
        'form': form,
        'exercises': exercises
    })


@login_required
def log_workout(request):
    if request.method == 'POST':
        form = LogWorkoutForm(request.user, request.POST)
        if form.is_valid():
            template = form.cleaned_data['template']
            return redirect('workouts:active_workout', template_id=template.id)
    else:
        form = LogWorkoutForm(request.user)
    
    return render(request, 'workouts/log_workout.html', {'form': form})

@login_required
def active_workout(request, template_id):
    template = get_object_or_404(WorkoutTemplate, id=template_id, user=request.user)
    
    if request.method == 'POST':
        # Process completed workout
        template_exercises = TemplateExercise.objects.filter(template=template)
        total_calories = sum(te.calories_burned for te in template_exercises)
        notes = request.POST.get('notes', '')
        
        completed_workout = CompletedWorkout.objects.create(
            user=request.user,
            template=template,
            name=template.name,
            calories_burned=total_calories,
            notes=notes
        )
        
        # Create a CompletedExercise for each exercise in the template
        for template_exercise in template_exercises:
            # Create default values for sets and reps
            sets_completed = template_exercise.sets
            reps_per_set = [template_exercise.reps] * sets_completed  # e.g., [10, 10, 10] for 3 sets of 10 reps
            
            CompletedExercise.objects.create(
                workout=completed_workout,
                exercise=template_exercise.exercise,
                sets_completed=sets_completed,
                reps_completed=reps_per_set,
                calories_burned=template_exercise.calories_burned
            )
            
        return redirect('workouts:workout_detail', workout_id=completed_workout.id)
    
    return render(request, 'workouts/active_workout.html', {
        'template': template
    })

@login_required
def workout_detail(request, workout_id):
    workout = get_object_or_404(CompletedWorkout, id=workout_id, user=request.user)
    completed_exercises = CompletedExercise.objects.filter(workout=workout)
    
    return render(request, 'workouts/workout_detail.html', {
        'workout': workout,
        'completed_exercises': completed_exercises
    })



logger = logging.getLogger(__name__)

@login_required
def exercise_suggestions(request):
    q = request.GET.get("q", "").strip()
    # only search when the user has typed at least 3 chars
    if len(q) < 3:
        return JsonResponse({"results": []})

    # 1) Grab & clean your API key
    raw_key = getattr(settings, "API_NINJAS_KEY", "")
    api_key = raw_key.strip()
    if not api_key:
        logger.error("API_NINJAS_KEY is empty or missing")
        return JsonResponse({"results": []})
    headers = {"X-Api-Key": api_key}

    api_url = "https://api.api-ninjas.com/v1/exercises"
    names = []

    # 2) Try searching by exercise name across all muscles
    try:
        resp = requests.get(
            api_url,
            params={"name": q},
            headers=headers,
            timeout=2
        )
        resp.raise_for_status()
        names = [e.get("name", "") for e in resp.json()]
    except requests.RequestException as e:
        logger.warning(f"Name lookup failed for '{q}': {e}")

    # 3) If nothing found, treat the query as a muscle name
    if not names:
        try:
            resp = requests.get(
                api_url,
                params={"muscle": q.lower()},
                headers=headers,
                timeout=2
            )
            resp.raise_for_status()
            names = [e.get("name", "") for e in resp.json()]
        except requests.RequestException as e:
            logger.warning(f"Muscle lookup failed for '{q}': {e}")

    # 4) Fallback to built‑ins if still empty
    if not names:
        COMMON = [
            "Push Up", "Pull Up", "Squat", "Deadlift", "Bench Press",
            "Shoulder Press", "Bicep Curl", "Tricep Extension", "Plank",
            "Lunge", "Crunch", "Leg Press", "Single Leg Deadlift"
        ]
        names = [ex for ex in COMMON if q.lower() in ex.lower()]

    return JsonResponse({"results": names})
