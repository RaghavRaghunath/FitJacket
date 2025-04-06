from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import WorkoutTemplate, Exercise, CompletedWorkout
from .forms import WorkoutTemplateForm, ExerciseForm, TemplateExerciseForm, LogWorkoutForm

@login_required
def workout_dashboard(request):
    templates = WorkoutTemplate.objects.filter(user=request.user)
    return render(request, 'workouts/dashboard.html', {
        'templates': templates
    })

@login_required
def create_template(request):
    if request.method == 'POST':
        form = WorkoutTemplateForm(request.POST)
        if form.is_valid():
            template = form.save(commit=False)
            template.user = request.user
            template.save()
    else:
        form = WorkoutTemplateForm()
    
    return render(request, 'workouts/create_template.html', {'form': form})

@login_required
def edit_template(request, template_id):
    template = get_object_or_404(WorkoutTemplate, id=template_id, user=request.user)
    
    if request.method == 'POST':
        form = TemplateExerciseForm(request.POST)
        if form.is_valid():
            template_exercise = form.save(commit=False)
            template_exercise.template = template
            template_exercise.save()
    else:
        form = TemplateExerciseForm()
    
    return render(request, 'workouts/edit_template.html', {
        'template': template,
        'form': form,
        'exercises': Exercise.objects.all()
    })

@login_required
def log_workout(request):
    if request.method == 'POST':
        form = LogWorkoutForm(request.user, request.POST)
        if form.is_valid():
            template = form.cleaned_data['template']
            return redirect('active_workout', template_id=template.id)
    else:
        form = LogWorkoutForm(request.user)
    
    return render(request, 'workouts/log_workout.html', {'form': form})

@login_required
def active_workout(request, template_id):
    template = get_object_or_404(WorkoutTemplate, id=template_id, user=request.user)
    
    if request.method == 'POST':
        # Process completed workout
        completed_workout = CompletedWorkout.objects.create(
            user=request.user,
            template=template,
            name=template.name
        )
        # Process each exercise (would need JavaScript for dynamic form handling)
        return redirect('workout_dashboard')
    
    return render(request, 'workouts/active_workout.html', {
        'template': template
    })

@login_required
def workout_dashboard(request):
    templates = WorkoutTemplate.objects.filter(user=request.user)
    recent_workouts = CompletedWorkout.objects.filter(user=request.user).order_by('-completed_at')[:3]
    
    return render(request, 'workouts/dashboard.html', {
        'templates': templates,
        'recent_workouts': recent_workouts
    })

