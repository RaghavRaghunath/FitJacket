from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import WorkoutTemplate, Exercise, CompletedWorkout, TemplateExercise, CompletedExercise
from .forms import WorkoutTemplateForm, ExerciseForm, TemplateExerciseForm, LogWorkoutForm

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
        print(total_calories)
        completed_workout = CompletedWorkout.objects.create(
            user=request.user,
            template=template,
            name=template.name,
            calories_burned=total_calories,
        )
        # Process each exercise (would need JavaScript for dynamic form handling)
        return redirect('workouts:workout_dashboard')
    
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