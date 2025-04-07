from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.urls import reverse_lazy
from django.contrib import messages
from .models import UserProfile, Workout
from .forms import UserProfileForm, WorkoutForm

# User Profile Views
@login_required
def profile_view(request):
    """View user's own profile"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    workouts = Workout.objects.filter(user=request.user).order_by('-date')[:5]
    
    context = {
        'profile': profile,
        'recent_workouts': workouts
    }
    return render(request, 'workouts/profile.html', context)

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Update user profile information"""
    model = UserProfile
    form_class = UserProfileForm
    template_name = 'workouts/profile_form.html'
    success_url = reverse_lazy('profile')
    
    def get_object(self):
        # Get or create profile for current user
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile
    
    def form_valid(self, form):
        messages.success(self.request, 'Your profile has been updated!')
        return super().form_valid(form)

# Workout Views
class WorkoutListView(LoginRequiredMixin, ListView):
    """View all workouts for the current user"""
    model = Workout
    template_name = 'workouts/workout_list.html'
    context_object_name = 'workouts'
    paginate_by = 10
    
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user).order_by('-date')

class WorkoutDetailView(LoginRequiredMixin, DetailView):
    """View details of a specific workout"""
    model = Workout
    template_name = 'workouts/workout_detail.html'
    
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user)

class WorkoutCreateView(LoginRequiredMixin, CreateView):
    """Create a new workout"""
    model = Workout
    form_class = WorkoutForm
    template_name = 'workouts/workout_form.html'
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Workout created successfully!')
        return super().form_valid(form)

class WorkoutUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Update an existing workout"""
    model = Workout
    form_class = WorkoutForm
    template_name = 'workouts/workout_form.html'
    
    def test_func(self):
        workout = self.get_object()
        return workout.user == self.request.user
    
    def form_valid(self, form):
        messages.success(self.request, 'Workout updated successfully!')
        return super().form_valid(form)

class WorkoutDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete a workout"""
    model = Workout
    success_url = reverse_lazy('workout_list')
    template_name = 'workouts/workout_confirm_delete.html'
    
    def test_func(self):
        workout = self.get_object()
        return workout.user == self.request.user
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Workout deleted successfully!')
        return super().delete(request, *args, **kwargs)x    